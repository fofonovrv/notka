import os
from celery import Celery
from celery.signals import after_setup_logger
from logging.config import dictConfig
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

app = Celery('core')
app.config_from_object('django.conf:settings', namespace='CELERY')

@after_setup_logger.connect
def setup_loggers(logger, **kwargs):
    dictConfig(settings.LOGGING)


app.autodiscover_tasks() 
