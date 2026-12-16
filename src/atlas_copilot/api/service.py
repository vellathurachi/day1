import asyncio

import httpx


async def fetch_url_bounded(
    client: httpx.AsyncClient,
    url: str,
    semaphore: asyncio.Semaphore,
    max_retries: int,
    timeout: float,
) -> str:
    async with semaphore:
        for attempt in range(max_retries):
            try:
                response = await client.get(url, timeout=timeout)
                if response.status_code in {429, 500, 502, 503, 504}:
                    raise httpx.HTTPStatusError(
                        f"Retryable status {response.status_code}",
                        request=response.request,
                        response=response,
                    )
                response.raise_for_status()
                return response.text
            except (httpx.TimeoutException, httpx.NetworkError, httpx.HTTPStatusError):
                if attempt == max_retries - 1:
                    raise
                await asyncio.sleep(0.5 * (2**attempt))
    raise RuntimeError("Unreachable retry state")
