from app.clients.privacy_client import PrivacyClient
from app.services.captcha_service import CaptchaService
from app.db.repositories.token_repository import TokenRepository
from app.schemas.auth import LoginRequest
from app.core.logger import logger

class AuthService:
    def __init__(self):
        self._privacy = PrivacyClient()
        self._captcha = CaptchaService()
        self._tokens = TokenRepository()

    async def login(self, data: LoginRequest) -> dict:
        cached = await self._tokens.get_valid_token(data.email)
        if cached:
            logger.info("Retornando token do cache, sem precisar resolver captcha")
            return {k: v for k, v in cached.items() if k != "cookies"}

        logger.info("Nenhum token válido em cache, resolvendo captcha...")
        turnstile_token = await self._captcha.solve_turnstile()
        raw, cookies = await self._privacy.login(
            email=data.email,
            password=data.password,
            turnstile_token=turnstile_token,
        )

        await self._tokens.save_token(data.email, raw, cookies)
        return raw

    async def close(self):
        await self._privacy.close()
        await self._captcha.close()