from pathlib import Path
from logging.config import dictConfig
import os
from config import settings
import dj_database_url
import json

API_VERSION = "1.0.0"
BASE_DIR = Path(__file__).resolve().parent.parent

# Создаем все необходимые папки и файлы
# DIR_LIST = ['logs', 'staticfiles', 'static']
# FILE_LIST = ['logs/main.log', 'logs/celery.log']

def ensure_dir_and_files_exist(dir_list, files):
	for dir in dir_list:
		if not os.path.exists(dir):
			os.makedirs(dir)
	
	for file in files:
		if not os.path.exists(file):
			with open(file, 'a'):
				pass

# ensure_dir_and_files_exist(DIR_LIST, FILE_LIST)

COMPRESS_ENABLED = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles/"
COMPRESS_ROOT = STATIC_ROOT
STATICFILES_DIRS = [BASE_DIR / "static"]
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
DEBUG = settings.DEBUG
SECRET_KEY = settings.SECRET_KEY
CSRF_TRUSTED_ORIGINS = settings.CSRF_TRUSTED_ORIGINS
ALLOWED_HOSTS = settings.ALLOWED_HOSTS
#LOGIN_URL=''
APPEND_SLASH = True
BOT_TOKEN = settings.bot_token

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'django_celery_beat',
    'corsheaders',
	#'ninja',

	'apps.system_api',
	'apps.main',
    'apps.users',
	'apps.notes'
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [TEMPLATE_DIR],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'



DATABASES = {
	"default": dj_database_url.parse(settings.DATABASE_URL)
}

AUTH_USER_MODEL = 'users.User'
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]



LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Celery Configuration Options
CELERY_CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'
CELERY_TIMEZONE = TIME_ZONE
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 6 * 60 * 60 # 6 hours
RABBITMQ_USER = settings.rabbitmq_user
RABBITMQ_PASS = settings.rabbitmq_pass
RABBITMQ_HOST = settings.rabbitmq_host
RABBITMQ_PORT = settings.rabbitmq_port
CELERY_BROKER_URL = f'amqp://{settings.rabbitmq_user}:{settings.rabbitmq_pass}@{settings.rabbitmq_host}:{settings.rabbitmq_port}//'
CELERY_RESULT_BACKEND = getattr(settings, 'redis_url', 'rpc://')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TASK_DEFAULT_QUEUE = 'celery'
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_BROKER_CONNECTION_TIMEOUT = 20
CELERY_BROKER_CONNECTION_RETRY = True
CELERY_BROKER_CONNECTION_MAX_RETRIES = 10


CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}
# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'console': {
            'format': '%(asctime)s %(name)-12s %(levelname)-8s %(message)s',
        },
        'file': {
            'format': '%(asctime)s %(name)-12s %(levelname)-8s %(message)s'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'console'
        },
        # --- ОТКЛЮЧЕННЫЕ ФАЙЛОВЫЕ ХЕНДЛЕРЫ ---
        # Чтобы включить обратно: раскомментируй здесь и добавь названия ('main', 'celery') 
        # в списки handlers внутри loggers ниже.
        # 'main': {
        #     'level': settings.LOGGING_LEVEL,
        #     'class': 'logging.handlers.RotatingFileHandler',
        #     'formatter': 'file',
        #     'filename': 'logs/main.log',
        #     'backupCount': settings.LOGGING_BACKUP_COUNT, 
        #     'maxBytes': settings.LOGGING_MAX_BYTES,
        # },
        # 'celery': {
        #     'level': settings.LOGGING_LEVEL,
        #     'class': 'logging.handlers.RotatingFileHandler',
        #     'filename': 'logs/celery.log',
        #     'formatter': 'file',
        #     'backupCount': settings.LOGGING_BACKUP_COUNT,  
        #     'maxBytes':  settings.LOGGING_MAX_BYTES, 
        # },
    },
    'loggers': {
        '': {
            'level': settings.LOGGING_LEVEL,
            'handlers': ['console'], # Убрал 'main'
        },
        'celery': {
            'level': settings.LOGGING_LEVEL,
            'handlers': ['console'], # Убрал 'celery'
            'propagate': False,
        },
        'django.utils.autoreload': {
            'level': 'INFO',
            'handlers': ['console'],
            'propagate': False,
        },
        'django.db.backends': {
            'level': 'INFO',
            'handlers': ['console'],
            'propagate': False,
        },
        'aiormq.connection': {
            'level': 'INFO',
            'handlers': ['console'],
            'propagate': False,
        },
        'django.template.base': {
            'level': 'DEBUG',
            'handlers': ['console'],
            'propagate': False,
        },
        'PIL.Image': { 
            'handlers': ['console'],
            'level': 'WARNING', 
            'propagate': False,
        },
    }
}
dictConfig(LOGGING)


NINJA_JWT = {
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# Список допустимых API токенов для сервисов (например, Telegram-бота)
API_TOKENS = settings.API_TOKENS


CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": settings.redis_url,
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}

# Использовать Redis для хранения сессий (опционально)
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"