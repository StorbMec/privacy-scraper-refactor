from app.clients.privacy_client import PrivacyClient
from app.db.repositories.token_repository import TokenRepository
from app.core.exceptions import PrivacyAuthError
from app.core.logger import logger
import re
from app.schemas.post import MediaCount

class PostService:
    def __init__(self):
        self._privacy = PrivacyClient()
        self._tokens = TokenRepository()

    async def get_media_count(self, email: str, profile_name: str) -> MediaCount:
        cached = await self._get_cached(email)
        cookies = cached.get("cookies", {})
        if not cookies:
            raise PrivacyAuthError("Nenhum cookie salvo. Faça login novamente.", 401)

        html = await self._privacy.get_profile_page(cookies, profile_name)

        def extract(pattern: str) -> int:
            match = re.search(pattern, html, re.IGNORECASE)
            if not match:
                return 0
            raw = match.group(1).strip()
            cleaned = re.sub(r'[.,\s]', '', raw)
            return int(cleaned) if cleaned.isdigit() else 0

        total  = extract(r'data-filter="mosaico"[^>]*>\s*([\d][\d,.\s]*)')
        photos = extract(r'data-filter="fotos"[^>]*>\s*([\d][\d,.\s]*)')
        videos = extract(r'data-filter="videos"[^>]*>\s*([\d][\d,.\s]*)')
        paid   = extract(r'data-filter="pagos"[^>]*>\s*([\d][\d,.\s]*)')

        logger.info(f"Contagem de {profile_name}: total={total} fotos={photos} videos={videos} pagos={paid}")
        return MediaCount(total=total, photos=photos, videos=videos, paid=paid)

    async def get_chat_medias(self, email: str, page: int) -> list:
        cached = await self._get_cached(email)
        items = await self._privacy.get_chat_purchases(cached["token"], page)

        urls = []
        for item in items:
            if not item.get("isUnlocked"):
                continue
            for idx, media in enumerate(item.get("medias", [])):
                if media.get("isLocked"):
                    continue
                url = media.get("url")
                if not url:
                    continue
                media_type = media.get("type", "unknown")
                media_id = media.get("mediaId", "undefined")
                unique_id = f"{item['id']}_{idx}" if media_id == "undefined" else media_id
                urls.append({
                    "mediaId": unique_id,
                    "type": f"{media_type}_pago",
                    "url": url,
                    "postId": item.get("messageId", item["id"]),
                    "publishedDate": item.get("unlockedDate", ""),
                })

        logger.info(f"{len(urls)} mídias do chat na página {page}")
        return urls

    async def _get_cached(self, email: str) -> dict:
        cached = await self._tokens.get_valid_token(email)
        if not cached:
            raise PrivacyAuthError("Nenhum token válido para este email. Faça login primeiro.", 401)
        return cached

    async def get_media_urls(self, email: str, profile_name: str, page: int) -> list:
        cached = await self._get_cached(email)
        posts = await self._privacy.get_timeline(cached["token"], profile_name, page)

        urls = []
        for post in posts:
            for media in post.get("medias", []):
                if not media.get("isLocked", True):
                    urls.append({
                        "mediaId": media["mediaId"],
                        "type": media["type"],
                        "url": media["url"],
                        "postId": post["postId"],
                        "publishedDate": post["publishedDate"],
                    })

        logger.info(f"{len(urls)} mídias desbloqueadas na página {page} de {profile_name}")
        return urls

    async def get_mosaic_medias(self, email: str, profile_name: str, page: int) -> list:
        cached = await self._get_cached(email)
        cookies = cached.get("cookies", {})

        if not cookies:
            raise PrivacyAuthError("Nenhum cookie salvo para este email. Faça login novamente.", 401)

        items = await self._privacy.get_mosaic(cookies, profile_name, page)

        urls = []
        for post in items:
            if post.get("isLocked"):
                continue
            for media in post.get("files", []):
                if not media.get("mediaId") or media.get("isLocked"):
                    continue
                is_paid = (post.get("price", 0) or 0) > 0
                urls.append({
                    "mediaId": media["mediaId"],
                    "type": f"{media['type']}_pago" if is_paid else media["type"],
                    "url": media["url"],
                    "postId": post["postId"],
                    "publishedDate": post["postDate"],
                })

        logger.info(f"{len(urls)} mídias do mosaico na página {page} de {profile_name}")
        return urls

    async def close(self):
        await self._privacy.close()