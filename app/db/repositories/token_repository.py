from datetime import datetime, timezone
from app.db.mongo import mongodb
from app.core.logger import logger


class TokenRepository:
    def __init__(self):
        self.col = mongodb.get_db()["tokens"]

    async def get_valid_token(self, email: str) -> dict | None:
        now = datetime.now(timezone.utc)
        doc = await self.col.find_one({
            "email": email,
            "expiration": {"$gt": now},
        })
        if doc:
            logger.info(f"Token em cache encontrado para {email}")
            doc.pop("_id", None)
            return doc
        return None

    async def save_token(self, email: str, token_data: dict, cookies: dict = None) -> None:
        expiration = datetime.fromisoformat(
            token_data["expiration"].replace("Z", "+00:00")
        )
        doc = {
            "email": email,
            "token": token_data["token"],
            "tokenV1": token_data.get("tokenV1"),
            "expiration": expiration,
            "locale": token_data.get("locale"),
            "cookies": cookies or {},
            "saved_at": datetime.now(timezone.utc),
        }
        await self.col.update_one(
            {"email": email},
            {"$set": doc},
            upsert=True,
        )
        logger.success(f"Token salvo para {email} | expira {expiration} | cookies: {len(cookies or {})} itens")