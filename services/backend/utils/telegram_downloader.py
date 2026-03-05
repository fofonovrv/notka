import aiohttp
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


async def download_file_by_id(file_id: str) -> bytes | None:
    """
    Скачивает файл с серверов Telegram по его file_id.
    Возвращает содержимое файла в виде байтов.
    """
    bot_token = settings.BOT_TOKEN
    if not bot_token:
        logger.error("BOT_TOKEN не найден в настройках Django!")
        return None

    # 1. Получаем file_path
    get_file_url = f"https://api.telegram.org/bot{bot_token}/getFile?file_id={file_id}"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(get_file_url) as resp:
                if resp.status != 200:
                    logger.error(
                        f"Telegram API (getFile) вернул ошибку {resp.status}: {await resp.text()}"
                    )
                    return None
                data = await resp.json()
                file_path = data.get("result", {}).get("file_path")

            if not file_path:
                logger.error(f"Не удалось получить file_path для file_id: {file_id}")
                return None

            # 2. Скачиваем сам файл
            download_url = f"https://api.telegram.org/file/bot{bot_token}/{file_path}"
            async with session.get(download_url) as resp:
                if resp.status != 200:
                    logger.error(
                        f"Не удалось скачать файл {download_url}, статус: {resp.status}"
                    )
                    return None
                return await resp.read()

    except Exception as e:
        logger.error(f"Ошибка при скачивании файла из Telegram: {e}", exc_info=True)
        return None
