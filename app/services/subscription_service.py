from app.clients.privacy_client import PrivacyClient
from app.db.repositories.token_repository import TokenRepository
from app.core.exceptions import PrivacyAuthError
from app.core.logger import logger

class SubscriptionService:
    def __init__(self):
        self._privacy = PrivacyClient()
        self._tokens = TokenRepository()

    async def _get_token(self, email: str) -> str:
        cached = await self._tokens.get_valid_token(email)
        if not cached:
            raise PrivacyAuthError("Nenhum token válido para este email. Faça login primeiro.", 401)
        return cached["token"]

    async def get_following(self, email: str) -> list:
        token = await self._get_token(email)
        logger.info(f"Buscando following para {email}")
        results = await self._privacy.get_following(token)
        return [{**item, "expired": False} for item in results]

    async def get_expired(self, email: str) -> list:
        token = await self._get_token(email)
        logger.info(f"Buscando expirados para {email}")
        results = await self._privacy.get_expired(token)
        return [{**item, "expired": True} for item in results]

    async def get_all(self, email: str) -> list:
        token = await self._get_token(email)
        logger.info(f"Buscando following + expirados para {email}")

        following, expired = [
            [{**item, "expired": False} for item in await self._privacy.get_following(token)],
            [{**item, "expired": True} for item in await self._privacy.get_expired(token)],
        ]

        seen: dict[int, dict] = {}
        for item in following:
            seen[item["uid"]] = item
        for item in expired:
            if item["uid"] not in seen:
                seen[item["uid"]] = item

        merged = list(seen.values())
        logger.info(f"Total: {len(following)} ativos, {len(expired)} expirados, {len(merged)} únicos após merge")
        return merged

    async def close(self):
        await self._privacy.close()