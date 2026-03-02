import asyncio
import threading

secondary_loop = None
secondary_thread = None


def start_background_loop():
    """
    Запускает дополнительный цикл в отдельном потоке.
    Этот цикл используется для запуска асинхронных функций в фоне.
    Если цикл уже запущен, то функция ничего не делает.
    """
    global secondary_loop, secondary_thread
    if secondary_loop:  # уже запущен
        return

    secondary_loop = asyncio.new_event_loop()

    def run_loop(loop):
        asyncio.set_event_loop(loop)
        loop.run_forever()

    secondary_thread = threading.Thread(
        target=run_loop, args=(secondary_loop,), name="SecondaryLoop", daemon=True
    )
    secondary_thread.start()


def run_task(coro):
    """Запустить async-функцию в фоне"""
    if not secondary_loop:
        raise RuntimeError("Loop is not running")
    return asyncio.run_coroutine_threadsafe(coro, secondary_loop)
