# services/backend/src/apps/core/rabbitmq_publisher.py
import aio_pika
import json
import logging
from config import settings
from asyncio import Lock
import asyncio

logger = logging.getLogger(__name__)


class RabbitMQPublisher:
    _connection = None
    _channel = None
    _lock = Lock()

    @classmethod
    async def _get_channel(cls):
        """
        Получает или создает асинхронное соединение и канал к RabbitMQ.
        Использует блокировку, чтобы избежать одновременных попыток соединения.
        """
        async with cls._lock:
            if cls._channel is None or cls._connection.is_closed:
                try:
                    cls._connection = await aio_pika.connect_robust(
                        host=settings.rabbitmq_host,
                        port=int(settings.rabbitmq_port),
                        login=settings.rabbitmq_user,
                        password=settings.rabbitmq_pass,
                        # loop=settings.RABBITMQ_LOOP # В async-view Django, loop будет автоматом
                    )
                    cls._channel = await cls._connection.channel()
                    logger.info(
                        "Successfully connected to RabbitMQ and opened channel."
                    )
                except Exception as e:
                    logger.error(f"Failed to connect to RabbitMQ: {e}")
                    raise
            return cls._channel

    @classmethod
    async def publish_message(
        cls,
        queue_name: str,
        message: dict,
        routing_key: str = "",
        exchange_name: str = "",
    ):
        """
        Публикует сообщение в RabbitMQ.

        Args:
            queue_name (str): Имя очереди, куда будет отправлено сообщение.
            Если exchange_name не указан, сообщение будет напрямую отправлено в эту очередь.
            message (dict): Словарь с данными для отправки. Будет сериализован в JSON.
            routing_key (str): Ключ маршрутизации. По умолчанию пустая строка (для direct exchange).
            exchange_name (str): Имя обменника. По умолчанию пустая строка (для default exchange).
        """
        try:
            channel = await cls._get_channel()

            # Объявляем очередь. Если ее нет, она будет создана.
            # durable=True - очередь сохранится после перезапуска RabbitMQ
            await channel.declare_queue(queue_name, durable=True)

            # Публикуем сообщение
            await channel.default_exchange.publish(
                aio_pika.Message(
                    body=json.dumps(message).encode(),  # Сообщение должно быть байтами
                    content_type="application/json",
                ),
                routing_key=queue_name,  # Для default exchange routing_key = queue_name
            )
            logger.info(f"Message published to queue '{queue_name}': {message}")
        except Exception as e:
            logger.error(f"Error publishing message to RabbitMQ: {e}")
            # Возможно, нужно очистить соединение/канал при ошибке, чтобы переподключиться
            cls._channel = None
            cls._connection = None
            raise  # Переподнять исключение, чтобы вызывающий код мог его обработать

    @classmethod
    def publish_message_sync(queue_name: str, message: dict):
        """
        Синхронная "обёртка" для вызова из синхронного кода (например, Celery-задач).
        """
        try:
            # Пытаемся получить существующий цикл событий
            loop = asyncio.get_running_loop()
            # Если он есть, создаём задачу в нём
            loop.create_task(RabbitMQPublisher.publish_message(queue_name, message))
        except RuntimeError:
            # Если цикла нет, запускаем в новом
            asyncio.run(RabbitMQPublisher.publish_message(queue_name, message))
