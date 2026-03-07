from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from app.services.subscription_service import SubscriptionService
from app.schemas.subscription import Following
from app.core.exceptions import PrivacyAuthError, PrivacyRequestError

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


@router.get("", response_model=list[Following])
async def get_subscriptions(email: str, expired: Optional[bool] = Query(default=None)):
    service = SubscriptionService()
    try:
        if expired is None:
            return await service.get_all(email)
        elif expired:
            return await service.get_expired(email)
        else:
            return await service.get_following(email)
    except PrivacyAuthError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except PrivacyRequestError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    finally:
        await service.close()