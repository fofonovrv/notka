from django.conf import settings
from ninja.security import HttpBearer
from ninja.errors import HttpError
from django.contrib.auth import aget_user, get_user_model
from ninja_jwt.authentication import JWTAuth
from ninja_jwt.controller import NinjaJWTDefaultController
from ninja import Router
import logging
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = Router()

User = get_user_model()

class APITokenAuth(HttpBearer):
    async def authenticate(self, request, token):
        if hasattr(settings, 'API_TOKENS') and token in settings.API_TOKENS:
            return token
        raise HttpError(401, "Недействительный токен API")

@router.get("/version/")
async def get_version(request):
    # Убедитесь, что settings.API_VERSION настроен в вашем settings.py Django
    # Например: API_VERSION = "1.0.0"
    return {"version": getattr(settings, 'API_VERSION', 'Неизвестно')}

@router.get("/ami/", auth=JWTAuth())
async def ami(request):
    user = await aget_user(request)
    if not user.is_authenticated:
        raise HttpError(401, "Не аутентифицирован")
    return {
        "id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "telegram_id": getattr(user, 'telegram_id', None),
    }

class UserIn(BaseModel):
    telegram_id: int
    username: str = ""
    first_name: str = ""
    last_name: str = ""

@router.post("/user/", auth=APITokenAuth())
async def get_or_create_user(request, data: UserIn):
    logger.debug(f'Recive request from {data.username}')
    user, created = await User.objects.aget_or_create(
        telegram_id=data.telegram_id,
        defaults={
            "username": data.username,
            "first_name": data.first_name,
            "last_name": data.last_name
        }
    )
    return {
        "id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "telegram_id": user.telegram_id,
        "created": created,
    }