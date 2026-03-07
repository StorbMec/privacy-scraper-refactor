from curl_cffi.requests import AsyncSession
from app.clients.base_client import BaseClient
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import PrivacyAuthError, PrivacyRequestError
import time

class PrivacyClient(BaseClient):
    def __init__(self):
        super().__init__()
        self.base_url = settings.PRIVACY_BASE_URL
        self.web_url = "https://privacy.com.br"

    async def login(self, email: str, password: str, turnstile_token: str) -> tuple[dict, dict]:
        url = f"{self.base_url}/auth/login"
        payload = {
            "Email": email,
            "Password": password,
            "Document": None,
            "Locale": "pt-BR",
            "CanReceiveEmail": False,
            "TurnstileToken": turnstile_token,
            "TurnstileMode": "invisible",
        }
        logger.info(f"Autenticando usuário: {email}")
        try:
            response = await self._client.post(url, json=payload, headers=self._default_headers())
            logger.debug(f"Status: {response.status_code} | Body: {response.text}")

            if response.status_code == 401:
                raise PrivacyAuthError("Credenciais inválidas", 401)
            if response.status_code == 403:
                raise PrivacyAuthError(f"Acesso negado: {response.text}", 403)
            if response.status_code != 200:
                raise PrivacyRequestError(f"Erro inesperado: {response.status_code}", response.status_code)

            tokens = response.json()
            token_v1 = tokens.get("tokenV1")
            token_v2 = tokens.get("token")

            logger.info("Obtendo cookies de sessão via strangler...")
            strangler_url = f"{self.web_url}/strangler/Authorize?TokenV1={token_v1}&TokenV2={token_v2}"
            strangler_headers = {
                "Host": "privacy.com.br",
                "Referer": "https://privacy.com.br/auth?route=sign-in",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
            }
            strangler_response = await self._client.get(strangler_url, headers=strangler_headers)

            if strangler_response.status_code != 200:
                raise PrivacyRequestError(f"Erro ao obter cookies de sessão: {strangler_response.status_code}", 502)

            cookies = dict(self._client.cookies)
            logger.success(f"Login completo: {email} | {len(cookies)} cookies capturados")
            return tokens, cookies

        except PrivacyAuthError:
            raise
        except PrivacyRequestError:
            raise
        except Exception as e:
            raise PrivacyRequestError(f"Erro de conexão: {str(e)}", 503)

    async def get_timeline(self, token: str, profile_name: str, page: int) -> list:
        offset = page * 10
        url = f"{self.base_url}/timelinequeries/profile/{offset}/10/{profile_name}"
        headers = {**self._default_headers(), "authorization": f"Bearer {token}"}
        logger.info(f"Buscando timeline de {profile_name} offset {offset}...")
        try:
            response = await self._client.get(url, headers=headers)
            logger.debug(f"Status: {response.status_code} | Body: {response.text}")

            if response.status_code == 401:
                raise PrivacyAuthError("Token inválido ou expirado", 401)
            if response.status_code != 200:
                raise PrivacyRequestError(f"Erro inesperado: {response.status_code}", response.status_code)

            data = response.json()
            return data.get("items", []) if isinstance(data, dict) else data
        except PrivacyAuthError:
            raise
        except PrivacyRequestError:
            raise
        except Exception as e:
            raise PrivacyRequestError(f"Erro de conexão: {str(e)}", 503)

    async def get_following(self, token: str) -> list:
        url = f"{self.base_url}/profile/UserFollowing"
        params = {"page": 0, "limit": 999, "nickName": ""}
        headers = {**self._default_headers(), "authorization": f"Bearer {token}"}
        logger.info("Buscando subscriptions...")
        try:
            response = await self._client.get(url, params=params, headers=headers)
            if response.status_code == 401:
                raise PrivacyAuthError("Token inválido ou expirado", 401)
            if response.status_code != 200:
                raise PrivacyRequestError(f"Erro inesperado: {response.status_code}", response.status_code)
            return response.json()
        except PrivacyAuthError:
            raise
        except PrivacyRequestError:
            raise
        except Exception as e:
            raise PrivacyRequestError(f"Erro de conexão: {str(e)}", 503)

    async def get_expired(self, token: str) -> list:
        url = f"{self.base_url}/profile/UserExpired"
        params = {"page": 0, "limit": 999, "nickName": ""}
        headers = {**self._default_headers(), "authorization": f"Bearer {token}"}
        logger.info("Buscando subscriptions expiradas...")
        try:
            response = await self._client.get(url, params=params, headers=headers)
            if response.status_code == 401:
                raise PrivacyAuthError("Token inválido ou expirado", 401)
            if response.status_code != 200:
                raise PrivacyRequestError(f"Erro inesperado: {response.status_code}", response.status_code)
            return response.json()
        except PrivacyAuthError:
            raise
        except PrivacyRequestError:
            raise
        except Exception as e:
            raise PrivacyRequestError(f"Erro de conexão: {str(e)}", 503)

    async def get_mosaic(self, cookies: dict, profile_name: str, page: int) -> list:
        skip = page * 10
        url = f"{self.web_url}/Profile"
        params = {
            "handler": "PartialPosts",
            "skip": skip,
            "take": 10,
            "nomePerfil": profile_name,
            "filter": "mosaico",
            "_": str(int(time.time() * 1000)),
        }
        headers = {
            "accept": "*/*",
            "accept-language": "pt-BR,pt;q=0.9",
            "referer": f"{self.web_url}/profile/{profile_name}",
            "x-requested-with": "XMLHttpRequest",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/145.0.0.0 Safari/537.36",
        }
        logger.info(f"Buscando mosaico de {profile_name} skip {skip}...")
        try:
            response = await self._client.get(url, params=params, headers=headers, cookies=cookies)
            logger.debug(f"Status: {response.status_code} | Body: {response.text[:300]}")

            if response.status_code == 401:
                raise PrivacyAuthError("Cookie inválido ou expirado", 401)
            if response.status_code != 200:
                raise PrivacyRequestError(f"Erro inesperado: {response.status_code}", response.status_code)

            data = response.json()
            return data.get("mosaicItems", [])
        except PrivacyAuthError:
            raise
        except PrivacyRequestError:
            raise
        except Exception as e:
            raise PrivacyRequestError(f"Erro de conexão: {str(e)}", 503)

    async def get_chat_purchases(self, token: str, page: int) -> list:
        offset = page * 10
        url = f"{self.base_url}/timelinequeries/chat/purchases/{offset}/10"
        headers = {**self._default_headers(), "authorization": f"Bearer {token}"}
        logger.info(f"Buscando compras do chat offset {offset}...")
        try:
            response = await self._client.get(url, headers=headers)
            logger.debug(f"Status: {response.status_code} | Body: {response.text[:300]}")

            if response.status_code == 401:
                raise PrivacyAuthError("Token inválido ou expirado", 401)
            if response.status_code != 200:
                raise PrivacyRequestError(f"Erro inesperado: {response.status_code}", response.status_code)

            data = response.json()
            return data.get("items", []) if isinstance(data, dict) else data
        except PrivacyAuthError:
            raise
        except PrivacyRequestError:
            raise
        except Exception as e:
            raise PrivacyRequestError(f"Erro de conexão: {str(e)}", 503)

    async def get_profile_page(self, cookies: dict, profile_name: str) -> str:
        url = f"{self.web_url}/profile/{profile_name}"
        headers = {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "accept-language": "pt-BR,pt;q=0.9",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/145.0.0.0 Safari/537.36",
            "sec-fetch-mode": "navigate",
            "sec-fetch-dest": "document",
        }
        logger.info(f"Buscando página de perfil de {profile_name}...")
        try:
            response = await self._client.get(url, headers=headers, cookies=cookies)
            if response.status_code == 401:
                raise PrivacyAuthError("Cookie inválido ou expirado", 401)
            if response.status_code != 200:
                raise PrivacyRequestError(f"Erro inesperado: {response.status_code}", response.status_code)
            return response.text
        except PrivacyAuthError:
            raise
        except PrivacyRequestError:
            raise
        except Exception as e:
            raise PrivacyRequestError(f"Erro de conexão: {str(e)}", 503)