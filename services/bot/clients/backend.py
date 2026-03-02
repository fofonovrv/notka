import aiohttp
from config import settings
import logging
import json
from typing import Optional

logger = logging.getLogger(__name__)

class BackendClient:
    def __init__(self):
        self.base_url = settings.backend_url
        self.token = settings.backend_token
        self.timeout = settings.backend_timeout
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        self.session = aiohttp.ClientSession(timeout=timeout)
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

    async def close(self):
        await self.session.close()

    async def get_or_create_user_by_telegram_id(
        self, 
        telegram_id: int, 
        username: str, 
        first_name: str, 
        last_name: str
    ):
        url = f"{self.base_url}/api/user/"
        payload = {
            "telegram_id": telegram_id,
            "username": username,
            "first_name": first_name,
            "last_name": last_name
        }
        async with self.session.post(url, headers=self.headers, json=payload) as resp:
            if resp.status == 200:
                return await resp.json()
            else:
                logger.error(f"Error getting/creating user by telegram_id: {resp.status} {await resp.text()}")
                return None

    async def create_note(self, telegram_id: int, text: str) -> Optional[dict]:
        """Отправка заметки на бэкенд через HTTP POST."""
        url = f"{self.base_url}/api/notes/"
        payload = {
            "telegram_id": telegram_id,
            "text": text,
            "note_type": "TEXT"
        }
        try:
            async with self.session.post(url, json=payload, timeout=self.timeout) as resp:
                if resp.status == 201:
                    return await resp.json()
                logger.error(f"Ошибка создания заметки: {resp.status}")
                return None
        except Exception as e:
            logger.error(f"Ошибка запроса к бэкенду: {e}")
            return None