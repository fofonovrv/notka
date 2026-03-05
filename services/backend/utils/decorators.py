from functools import wraps
from django.contrib.auth import aget_user
from django.shortcuts import redirect


def async_login_required(view_func):
    """
    Асинхронный декоратор для проверки аутентификации пользователя.
    """

    @wraps(view_func)
    async def wrapper(request, *args, **kwargs):
        user = await aget_user(request)
        if not user.is_authenticated:
            return redirect("login")
        return await view_func(request, *args, **kwargs)

    return wrapper
