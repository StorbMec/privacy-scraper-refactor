from curl_cffi.requests import AsyncSession
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import CaptchaError

class CapMonsterClient:
    def __init__(self):
        self._client = AsyncSession(impersonate="chrome136")
        self.base_url = settings.CAPMONSTER_API_URL
        self.api_key = settings.CAPMONSTER_API_KEY

    async def create_turnstile_task(self, page_url: str, website_key: str) -> int:
        payload = {
            "clientKey": self.api_key,
            "task": {
                "type": "TurnstileTask",
                "websiteURL": page_url,
                "websiteKey": website_key,
            },
        }
        logger.info("Criando tarefa Turnstile no CapMonster...")
        response = await self._client.post(f"{self.base_url}/createTask", json=payload)

        if response.status_code != 200:
            raise CaptchaError(f"Erro ao criar tarefa: {response.text}")

        data = response.json()
        if data.get("errorId") != 0:
            raise CaptchaError(f"CapMonster error: {data.get('errorDescription')}")

        return data["taskId"]

    async def get_task_result(self, task_id: int) -> dict:
        payload = {"clientKey": self.api_key, "taskId": task_id}
        response = await self._client.post(f"{self.base_url}/getTaskResult", json=payload)

        if response.status_code != 200:
            raise CaptchaError(f"Erro ao consultar tarefa: {response.text}")

        data = response.json()
        if data.get("errorId") != 0:
            raise CaptchaError(f"CapMonster error: {data.get('errorDescription')}")

        return data

    async def close(self):
        await self._client.close()