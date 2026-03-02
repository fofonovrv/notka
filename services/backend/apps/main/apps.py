from django.apps import AppConfig
from django.apps import AppConfig
import asyncio
import threading


class MainConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.main'

    def ready(self):
        from . import background
        background.start_background_loop()



