import asyncio
import aio_pika
import json
import logging
from typing import Callable, Dict, Any, Awaitable

logger = logging.getLogger(__name__)


class RabbitMQConsumer:
    """
    Класс для управления подключением к RabbitMQ и потреблением сообщений из очередей.
    """

    def __init__(self, host: str, port: int, user: str, password: str):
        self._host = host
        self._port = port
        self._user = user
        self._password = password
        self._connection: aio_pika.RobustConnection | None = None
        self._channel: aio_pika.Channel | None = None
        self._consumers: Dict[str, asyncio.Task] = {}  # Для хранения задач потребителей

    async def connect(self):
        """Устанавливает стабильное соединение с RabbitMQ."""
        if self._connection and not self._connection.is_closed:
            return

        try:
            self._connection = await aio_pika.connect_robust(
                host=self._host,
                port=self._port,
                login=self._user,
                password=self._password,
                # loop=asyncio.get_event_loop() # aio_pika сам подхватывает текущий loop
            )
            self._channel = await self._connection.channel()
            logger.info("Successfully connected to RabbitMQ and opened channel.")
            # Дополнительно: можно настроить QOS (Quality of Service)
            # await self._channel.set_qos(prefetch_count=10) # Обрабатывать не более 10 сообщений одновременно
        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}", exc_info=True)
            raise

    async def disconnect(self):
        """Закрывает соединение с RabbitMQ."""
        for queue_name, task in self._consumers.items():
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    logger.info(f"Consumer task for queue '{queue_name}' cancelled.")
        self._consumers.clear()

        if self._channel:
            try:
                await self._channel.close()
                logger.info("RabbitMQ channel closed.")
            except Exception as e:
                logger.warning(f"Error closing RabbitMQ channel: {e}")
        self._channel = None

        if self._connection:
            try:
                await self._connection.close()
                logger.info("RabbitMQ connection closed.")
            except Exception as e:
                logger.warning(f"Error closing RabbitMQ connection: {e}")
        self._connection = None

    async def start_consuming(
        self, queue_name: str, handler: Callable[[Dict[str, Any]], Awaitable[None]]
    ):
        """
        Начинает слушать сообщения из указанной очереди.
        Каждое сообщение будет передано в асинхронный handler.
        """
        if not self._channel:
            await self.connect()  # Попытка переподключиться, если нет канала

        if queue_name in self._consumers and not self._consumers[queue_name].done():
            logger.warning(f"Consumer for queue '{queue_name}' is already running.")
            return

        try:
            queue = await self._channel.declare_queue(queue_name, durable=True)
            logger.info(f"Declared queue: '{queue_name}'")

            async def consumer_task():
                async with queue.iterator() as queue_iter:
                    async for message in queue_iter:
                        async with message.process():
                            try:
                                payload = json.loads(message.body.decode("utf-8"))
                                await handler(payload)
                            except json.JSONDecodeError:
                                logger.error(
                                    f"Failed to decode JSON from message: {message.body.decode('utf-8')}",
                                    exc_info=True,
                                )
                            except Exception as e:
                                logger.error(
                                    f"Error in message handler for queue '{queue_name}': {e}",
                                    exc_info=True,
                                )
                                # Если обработка сообщения упала, можно Nack-нуть его,
                                # чтобы оно вернулось в очередь или ушло в DLQ (Dead Letter Queue)
                                # await message.nack()
                                # Для простоты пока просто логируем и acknowledge (process())
                                # Чтобы сообщение не пропадало, можно настроить retry_count и DLQ

            task = asyncio.create_task(consumer_task())
            self._consumers[queue_name] = task
            logger.info(f"Started consuming messages from queue: '{queue_name}'")
        except Exception as e:
            logger.error(
                f"Failed to start consuming from queue '{queue_name}': {e}",
                exc_info=True,
            )
            raise

    async def stop_consuming(self, queue_name: str):
        """Останавливает потребление из конкретной очереди."""
        if queue_name in self._consumers:
            task = self._consumers.pop(queue_name)
            if not task.done():
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    logger.info(f"Consumer task for queue '{queue_name}' cancelled.")
        else:
            logger.warning(f"No active consumer found for queue '{queue_name}'.")

    async def publish_message(self, queue_name: str, message: dict):
        """Отправляет сообщение в указанную очередь."""
        if not self._channel:
            await self.connect()

        await self._channel.declare_queue(queue_name, durable=True)

        await self._channel.default_exchange.publish(
            aio_pika.Message(
                body=json.dumps(message).encode("utf-8"),
                content_type="application/json",
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            ),
            routing_key=queue_name,
        )
        logger.info(f"Message published to queue '{queue_name}'")
