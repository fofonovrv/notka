from config import settings, storage

import asyncio
import logging
from datetime import timedelta
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram_dialog import setup_dialogs

from clients.backend import BackendClient
from clients.rabbitmq import RabbitMQConsumer
from dialogs import dialogs

#from handlers import user_router, admin_router, all_router 
from handlers.user import user_router
from middlewares.user_middleware import UserMiddleware

logger = logging.getLogger(__name__)

async def main():
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode="Markdown")
    )
    dp = Dispatcher(storage=storage)

    # --- 2. Настройка middleware и клиентов ---
    rabbitmq_consumer = RabbitMQConsumer(
        host=settings.rabbitmq_host,
        port=int(settings.rabbitmq_port),
        user=settings.rabbitmq_user,
        password=settings.rabbitmq_pass
    )

    backend_client = BackendClient()
    dp['backend_client'] = backend_client
    dp['rabbitmq_consumer'] = rabbitmq_consumer

    # Если потребуется middlware
    dp.update.outer_middleware(UserMiddleware(backend_client))

    # Порядок регистрации хендлеров очень важен!!!
    # dp.include_router(admin_router)
    dp.include_router(user_router)
    # dp.include_router(llm_chat_router)

    # for dialog in dialogs:
    #     dp.include_router(dialog)
    
    # dp.include_router(all_router)

    setup_dialogs(dp)
    
    # --- 1. Обработчик произвольного текста (Admin/Generic) ---
    async def simple_text_handler(payload: dict):
        tg_id = payload.get("telegram_id")
        text = payload.get("text")
        if tg_id and text:
            await bot.send_message(chat_id=tg_id, text=text)

    # --- 2. Обработчик системных событий заметок ---
    async def note_action_handler(payload: dict):
        tg_id = payload.get("telegram_id")
        action = payload.get("action")
        note_id = payload.get("note_id")
        text = payload.get("text", "Готово!")
        
        if action == "note_created_success":
            # Пока просто отправляем текст, но здесь будет вызов aiogram-dialog
            await bot.send_message(
                chat_id=tg_id, 
                text=f"{text}\n\nЧто сделаем с этой записью?",
                # Здесь позже добавим ReplyMarkup с кнопками
            )
        elif action == "note_created_error":
            await bot.send_message(chat_id=tg_id, text=f"⚠️ {text}")

    try:
        # Запускаем консьюмеры RabbitMQ
        await rabbitmq_consumer.connect()
        await rabbitmq_consumer.start_consuming("outbound_telegram_messages", simple_text_handler)
        await rabbitmq_consumer.start_consuming("outbound_messages", note_action_handler)
        
        logger.info("📡 RabbitMQ consumers (Generic & System) started.")

        await bot.delete_webhook(drop_pending_updates=True)
        logger.info("Starting polling...")
        await dp.start_polling(bot)
    
    finally:
        # Корректное закрытие всех соединений при остановке
        await backend_client.close()
        await rabbitmq_consumer.disconnect()
        await bot.session.close()
        logger.info("Bot stopped, connections closed.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped manually.")