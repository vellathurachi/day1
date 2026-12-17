from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LLMMessage:
    role: str
    content: str


@dataclass(frozen=True)
class LLMCompletion:
    content: str
    prompt_tokens: int
    completion_tokens: int
    model: str


class LLMProvider(Protocol):
    async def complete(
        self,
        messages: list[LLMMessage],
        *,
        max_tokens: int,
        timeout: float,
    ) -> LLMCompletion: ...
