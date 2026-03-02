import json
import logging
from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User
from clients.backend import BackendClient

logger = logging.getLogger(__name__)

class UserMiddleware(BaseMiddleware):
    def __init__(self, backend_client: BackendClient, cache_ttl: int = 3600):
        self.backend = backend_client
        self.cache_ttl = cache_ttl
        super().__init__()

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        tg_user: User = data.get("event_from_user")
        if not tg_user or tg_user.is_bot:
            return await handler(event, data)

        # 1. Пробуем найти в FSM Storage (Redis), который уже есть в aiogram
        # Мы можем использовать кастомный ключ для кэша профиля
        redis = data['state'].storage.redis
        cache_key = f"user_profile:{tg_user.id}"
        
        user_data = await redis.get(cache_key)
        
        if user_data:
            # logger.info(f"User {tg_user.id} found in cache")
            data["user"] = json.loads(user_data)
        else:
            # 2. Если в кэше нет — идем в Бэкенд
            logger.info(f"User {tg_user.id} not in cache, calling backend")
            user_data_obj = await self.backend.get_or_create_user_by_telegram_id(
                telegram_id=tg_user.id,
                username=tg_user.username or f"user_{tg_user.id}",
                first_name=tg_user.first_name,
                last_name=tg_user.last_name or ""
            )
            
            if user_data_obj:
                # 3. Сохраняем в кэш на 1 час (cache_ttl)
                await redis.set(
                    cache_key, 
                    json.dumps(user_data_obj), 
                    ex=self.cache_ttl
                )
                data["user"] = user_data_obj
            else:
                # Если бэкенд упал, можем либо прервать, либо пропустить "как есть"
                data["user"] = None

        return await handler(event, data)