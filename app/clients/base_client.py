from curl_cffi.requests import AsyncSession
from app.core.config import settings

class BaseClient:
    def __init__(self):
        self._client = AsyncSession(impersonate="chrome136")

    def _default_headers(self) -> dict:
        return {
            "accept": "application/json, text/plain, */*",
            "accept-language": "pt-BR",
            "content-type": "application/json",
            "origin": "https://privacy.com.br",
            "referer": "https://privacy.com.br/",
        }

    async def close(self):
        await self._client.close()