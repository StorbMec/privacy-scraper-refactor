from fastapi import APIRouter, HTTPException, Query
from app.services.post_service import PostService
from app.schemas.post import MediaPageResponse
from app.core.exceptions import PrivacyAuthError, PrivacyRequestError

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("/medias", response_model=MediaPageResponse)
async def get_medias(email: str, profile_name: str, page: int = Query(default=0, ge=0)):
    service = PostService()
    try:
        items = await service.get_media_urls(email, profile_name, page)
        return {"page": page, "total": len(items), "hasMore": len(items) > 0, "items": items}
    except PrivacyAuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except PrivacyRequestError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    finally:
        await service.close()


@router.get("/mosaic", response_model=MediaPageResponse)
async def get_mosaic(email: str, profile_name: str, page: int = Query(default=0, ge=0)):
    service = PostService()
    try:
        items = await service.get_mosaic_medias(email, profile_name, page)
        return {"page": page, "total": len(items), "hasMore": len(items) > 0, "items": items}
    except PrivacyAuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except PrivacyRequestError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    finally:
        await service.close()

@router.get("/chat", response_model=MediaPageResponse)
async def get_chat(email: str, page: int = Query(default=0, ge=0)):
    service = PostService()
    try:
        items = await service.get_chat_medias(email, page)
        return {"page": page, "total": len(items), "hasMore": len(items) > 0, "items": items}
    except PrivacyAuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except PrivacyRequestError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    finally:
        await service.close()

from app.schemas.post import MediaPageResponse, MediaCount

@router.get("/count", response_model=MediaCount)
async def get_count(email: str, profile_name: str):
    service = PostService()
    try:
        return await service.get_media_count(email, profile_name)
    except PrivacyAuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except PrivacyRequestError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    finally:
        await service.close()