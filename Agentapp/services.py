import asyncio
import logging
from typing import TypeVar

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

T = TypeVar("T")
logger = logging.getLogger(__name__)


class EcommerceAPIClient:
    def __init__(self, base_url: str, timeout: float = 10.0, max_retries: int = 3) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    async def _get(self, path: str) -> dict:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}{path}")
            response.raise_for_status()
            return response.json()

    async def get_json(self, path: str) -> dict:
        return await self._get_with_retry(path)

    async def get_json_list(self, path: str) -> list[dict]:
        return await self._get_list_with_retry(path)

    @retry(
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.TransportError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.25, min=0.25, max=2),
        reraise=True,
    )
    async def _get_with_retry(self, path: str) -> dict:
        logger.debug("GET %s%s", self.base_url, path)
        return await self._get(path)

    @retry(
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.TransportError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.25, min=0.25, max=2),
        reraise=True,
    )
    async def _get_list_with_retry(self, path: str) -> list[dict]:
        logger.debug("GET %s%s", self.base_url, path)
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.base_url}{path}")
            response.raise_for_status()
            return response.json()
