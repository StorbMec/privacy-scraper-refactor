import asyncio
from app.clients.capmonster_client import CapMonsterClient
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import CaptchaError


class CaptchaService:
    def __init__(self):
        self._client = CapMonsterClient()

    def _check_configured(self):
        if not settings.CAPMONSTER_API_KEY:
            raise CaptchaError("CAPMONSTER_API_KEY não configurada no .env")

    async def solve_turnstile(
        self,
        page_url: str = "https://privacy.com.br/auth",
        website_key: str = "0x4AAAAAACDFv8IsPDbdsS-x",
    ) -> str:
        self._check_configured()

        task_id = await self._client.create_turnstile_task(page_url, website_key)
        logger.info(f"Tarefa criada: {task_id}. Aguardando solução...")

        for attempt in range(1, settings.CAPTCHA_MAX_ATTEMPTS + 1):
            await asyncio.sleep(settings.CAPTCHA_POLL_INTERVAL)

            result = await self._client.get_task_result(task_id)
            status = result.get("status")

            logger.debug(f"Tentativa {attempt}/{settings.CAPTCHA_MAX_ATTEMPTS} — status: {status}")

            if status == "ready":
                token = result.get("solution", {}).get("token")
                if not token:
                    raise CaptchaError("Solução recebida mas token ausente")
                logger.success("Captcha resolvido com sucesso!")
                return token

        raise CaptchaError("Timeout: captcha não resolvido dentro do limite de tentativas")

    async def close(self):
        await self._client.close()