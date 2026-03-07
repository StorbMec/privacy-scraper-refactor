from fastapi import APIRouter, HTTPException
from app.schemas.auth import LoginRequest
from app.services.auth_service import AuthService
from app.core.exceptions import PrivacyAuthError, PrivacyRequestError, CaptchaError

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.delete("/cache")
async def clear_cache(email: str):
    from app.db.repositories.token_repository import TokenRepository
    repo = TokenRepository()
    await repo.col.delete_one({"email": email})
    return {"message": f"Cache removido para {email}"}

@router.post("/login")
async def login(body: LoginRequest):
    service = AuthService()
    try:
        return await service.login(body)
    except (PrivacyAuthError, CaptchaError) as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except PrivacyRequestError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    finally:
        await service.close()