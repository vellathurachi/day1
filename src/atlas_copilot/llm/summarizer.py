import json
import time
import uuid

from pydantic import ValidationError

from atlas_copilot.api.schemas import (
    CallTelemetry,
    SummarizeRequest,
    SummarizeResponse,
    TicketSummaryOutput,
)
from atlas_copilot.config import Settings
from atlas_copilot.llm.base import LLMMessage, LLMProvider
from atlas_copilot.llm.telemetry import persist_telemetry


class CostCapExceededError(Exception):
    pass


class ModelValidationExhaustedError(Exception):
    pass


SYSTEM_PROMPT = (
    "You are a support ticket triage engine. Return ONLY valid JSON matching: "
    '{"severity": "low|medium|high|critical", "category": "string", '
    '"entities": ["string"], "summary": "string (10-500 chars)"}.'
)


def _strip_fences(raw: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])
    return text.strip()


def _compute_cost(
    prompt_tokens: int, completion_tokens: int, settings: Settings
) -> float:
    in_cost = (prompt_tokens / 1000.0) * settings.llm_input_cost_per_1k
    out_cost = (completion_tokens / 1000.0) * settings.llm_output_cost_per_1k
    return round(in_cost + out_cost, 6)


async def summarize_ticket(
    request: SummarizeRequest,
    provider: LLMProvider,
    settings: Settings,
) -> SummarizeResponse:
    request_id = str(uuid.uuid4())
    start = time.perf_counter()

    # 1. Pre-flight worst-case cost check
    est_prompt_tokens = max(1, (len(SYSTEM_PROMPT) + len(request.text)) // 4)
    est_max_cost = _compute_cost(est_prompt_tokens, settings.llm_max_tokens, settings)
    if est_max_cost > settings.llm_max_cost_usd:
        telemetry = CallTelemetry(
            request_id=request_id,
            model=settings.llm_model,
            attempts=0,
            prompt_tokens=est_prompt_tokens,
            completion_tokens=0,
            total_cost_usd=est_max_cost,
            latency_ms=round((time.perf_counter() - start) * 1000, 2),
            status="cost_cap_exceeded",
        )
        await persist_telemetry(settings.telemetry_path, telemetry)
        raise CostCapExceededError(
            f"Estimated max cost ${est_max_cost:.5f} exceeds cap ${settings.llm_max_cost_usd:.5f}."
        )

    messages: list[LLMMessage] = [
        LLMMessage(role="system", content=SYSTEM_PROMPT),
        LLMMessage(role="user", content=request.text),
    ]

    total_prompt = 0
    total_completion = 0
    last_error = "Unknown validation error"

    # 2. Attempt call + retry on malformed JSON or Pydantic ValidationError
    for attempt in range(1, settings.llm_max_retries + 2):
        completion = await provider.complete(
            messages,
            max_tokens=settings.llm_max_tokens,
            timeout=settings.llm_timeout_seconds,
        )
        total_prompt += completion.prompt_tokens
        total_completion += completion.completion_tokens
        running_cost = _compute_cost(total_prompt, total_completion, settings)

        if running_cost > settings.llm_max_cost_usd:
            telemetry = CallTelemetry(
                request_id=request_id,
                model=completion.model,
                attempts=attempt,
                prompt_tokens=total_prompt,
                completion_tokens=total_completion,
                total_cost_usd=running_cost,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status="cost_cap_exceeded",
            )
            await persist_telemetry(settings.telemetry_path, telemetry)
            raise CostCapExceededError(f"Cumulative cost ${running_cost:.5f} hit cap.")

        try:
            parsed = json.loads(_strip_fences(completion.content))
            validated = TicketSummaryOutput.model_validate(parsed)
            telemetry = CallTelemetry(
                request_id=request_id,
                model=completion.model,
                attempts=attempt,
                prompt_tokens=total_prompt,
                completion_tokens=total_completion,
                total_cost_usd=running_cost,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status="success",
            )
            await persist_telemetry(settings.telemetry_path, telemetry)
            return SummarizeResponse(
                ticket_id=request.ticket_id,
                result=validated,
                telemetry=telemetry,
            )
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = str(exc)
            messages.append(LLMMessage(role="assistant", content=completion.content))
            messages.append(
                LLMMessage(
                    role="user",
                    content=f"Invalid JSON/schema: {last_error}. Return ONLY valid JSON matching the schema.",
                )
            )

    telemetry = CallTelemetry(
        request_id=request_id,
        model=settings.llm_model,
        attempts=settings.llm_max_retries + 1,
        prompt_tokens=total_prompt,
        completion_tokens=total_completion,
        total_cost_usd=_compute_cost(total_prompt, total_completion, settings),
        latency_ms=round((time.perf_counter() - start) * 1000, 2),
        status="validation_failed",
    )
    await persist_telemetry(settings.telemetry_path, telemetry)
    raise ModelValidationExhaustedError(
        f"Model failed schema validation after retries: {last_error}"
    )
