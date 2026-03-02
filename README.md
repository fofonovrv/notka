
# 📝 Notka

**Notka** — это сервис для управления заметками с доступом через REST API и Telegram-бота. Проект построен на принципах микросервисной архитектуры с использованием асинхронного стека Python.


##  Архитектура и Дизайн-решения

###  Модель взаимодействия

Проект использует комбинированный подход для баланса между скоростью отклика и надежностью:

1. **Bot → Backend (HTTP POST):** Создание заметок и регистрация пользователей происходит через синхронные REST-эндпоинты. 
   - *Почему:* Это дает мгновенную валидацию данных (бот сразу знает, сохранен ли текст) и упрощает API.

2. **Backend → Celery (Internal Task):** Если заметка требует обработки (AI-анализ, извлечение тегов), Django инициирует фоновую задачу. 
   - *Почему:* Веб-сервер не ждет завершения тяжелых операций и сразу отвечает боту.

3. **Backend/Worker → Bot (RabbitMQ `outbound_messages`):** Результаты долгой обработки или системные уведомления отправляются в асинхронную шину. 
   - *Почему:* Бот слушает очередь и «досылает» пользователю информацию (например, «Я проанализировал твою заметку и добавил теги #работа»).
---

## Технологический стек

* **Core:** Python 3.12, Django 5.x (Django Ninja), Pydantic.
* **Bot:** Aiogram 3.x.
* **Async Tasks:** Celery + RabbitMQ (Worker & Beat).
* **Database:** PostgreSQL 15.
* **Caching:** Redis 7.
* **Infrastructure:** Docker, Docker Compose, Nginx.
* **CI/CD:** GitHub Actions, GHCR (GitHub Container Registry).
* **Tooling:** `uv` (package manager), `ruff` (linter).

---

## Локальная разработка

Я использую паттерн **Override** для разработки. Код монтируется внутрь контейнеров, работает Hot-Reload.

### 1. Подготовка
Создайте файл `.env` в корне проекта (см. пример ниже) и файл `docker-compose.override.yml` для локального запуска.

**`docker-compose.override.yml`** (добавлен в .gitignore):
```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./services/backend
    volumes:
      - ./services/backend:/app
    command: uvicorn core.asgi:application --host 0.0.0.0 --port 8000 --reload

  worker:
    build:
      context: ./services/backend
    volumes:
      - ./services/backend:/app
    command: celery -A core worker --pool=threads -c 50 --autoreload

  beat:
    build:
      context: ./services/backend
    volumes:
      - ./services/backend:/app

  bot:
    build:
      context: ./services/bot
    volumes:
      - ./services/bot:/app
```

### 2. Запуск

Используйте `Makefile` для удобства:

```Bash
# Запустить проект (в фоне)
make up

# Посмотреть логи
make logs

# Пересобрать контейнеры (если изменились зависимости)
make build

# Остановить проект
make down
```

---

## Деплой (CI/CD)

Деплой реализован по принципу **Immutable Infrastructure**. Образы собираются в GitHub Actions, пушатся в GHCR, а сервер просто скачивает их и перезапускает контейнеры.

### Предварительная настройка сервера (VPS)

1. **Установите Docker и Docker Compose** на сервере.
    
2. **Авторизация в GHCR:**
    
    - Создайте в GitHub **PAT (Personal Access Token)** с правами `read:packages`.
        
    - Зайдите на сервер по SSH и выполните один раз:
        
        ```Bash
        echo "ВАШ_ТОКЕН" | docker login ghcr.io -u ВАШ_GITHUB_NICKNAME --password-stdin
        ```
        
3. **Подготовка папок:** Создайте папку `/opt/notka`. Скопируйте туда `docker-compose.yml` (PROD версию, без build-секций!) и `.env`.
    
    Структура на сервере:
    
    ```Plaintext
    /opt/notka/
    ├── docker-compose.yml  # Только image: ghcr.io/..., без build
    ├── .env                # Продовые переменные
    └── volumes/            # Создастся автоматически
    ```
    

### Настройка GitHub Actions

В репозитории (`Settings -> Secrets and variables -> Actions`) должны быть добавлены секреты:

- `SSH_HOST`: IP сервера.
    
- `SSH_PORT`: Порт (обычно 22).
    
- `SSH_USERNAME`: Имя пользователя (например, root).
    
- `SSH_PRIVATE_KEY`: Приватный SSH ключ для доступа к серверу.
    

### Процесс деплоя (Автоматически)

При пуше в ветку `main`:

1. **Quality Check:** Запускается `ruff` (линтер) и тесты.
    
2. **Build & Push:** Собираются Docker-образы (`backend`, `bot`) и пушатся в `ghcr.io/ваш-ник/notka_backend:latest`.
    
3. **Deploy:** GitHub Actions подключается к серверу по SSH и выполняет:
    
    ```Bash
    docker compose pull   # Скачивает новые слои
    docker compose up -d  # Перезапускает изменившиеся сервисы
    docker image prune -f # Удаляет старые образы
    ```
    

---

## Конфигурация (.env)

Пример файла `.env`. 



```TOML
# --- Django ---
SECRET_KEY=your_secret_key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,backend
DJANGO_SETTINGS_MODULE=core.settings

# --- Database ---
POSTGRES_DB=backend_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

# --- Redis ---
REDIS_HOST=redis
REDIS_PORT=6379

# --- RabbitMQ ---
RABBITMQ_DEFAULT_USER=guest
RABBITMQ_DEFAULT_PASS=guest
RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672

# --- Bot ---
BOT_TOKEN=your_telegram_bot_token
```

---

## Структура проекта

```Plaintext
.
├── .github/workflows/   # CI/CD пайплайны
├── services/
│   ├── backend/         # Django + Ninja + Celery
│   │   ├── core/        # Основные настройки (settings, asgi, celery app)
│   │   ├── apps/        # Приложения (api, notes, users)
│   │   └── Dockerfile   # Multistage build with UV
│   └── bot/             # Aiogram Bot
│       └── Dockerfile   # Multistage build with UV
├── volumes/             # Данные (DB, Media)
├── docker-compose.yml   # Базовый конфиг (PROD)
└── Makefile             # Утилиты запуска
```