from aiogram import Router, types, F
from aiogram.filters import CommandStart
from clients.rabbitmq import RabbitMQConsumer
from clients.backend import BackendClient
import logging

logger = logging.getLogger(__name__)
user_router = Router()


@user_router.message(CommandStart())
async def cmd_start(message: types.Message, backend_client: BackendClient):
    """Регистрация пользователя через REST API."""
    user = await backend_client.get_or_create_user_by_telegram_id(
        telegram_id=message.from_user.id,
        username=message.from_user.username or f"user_{message.from_user.id}",
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name or "",
    )

    if user:
        await message.answer(
            f"Привет, {message.from_user.first_name}! ✨\n\n"
            "Я твоя персональная **Нотка**. Присылай мне любые мысли, "
            "ссылки или голосовые — я всё бережно сохраню."
        )
    else:
        await message.answer("❌ Не удалось связаться с базой данных. Попробуй позже.")


@user_router.message(F.text)
async def handle_quick_note(
    message: types.Message,
    user: dict,
    backend_client: BackendClient,
    rabbitmq_consumer: RabbitMQConsumer,
):
    """Отправка заметки в очередь RabbitMQ."""
    logger.info(f"Заметка от пользователя БД ID: {user.get('id')}")
    # 1. Сразу шлем HTTP запрос
    result = await backend_client.create_note(
        telegram_id=message.from_user.id, text=message.text
    )

    if result:
        # 2. Мгновенный синхронный ответ
        await message.answer(f"✅ Сохранил! (ID: {result.get('id')})")
    else:
        await message.answer("❌ Ой, бэкенд приболел. Не удалось сохранить.")
