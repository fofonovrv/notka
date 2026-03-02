# Переменные
DC = docker compose
LOGS = $(DC) logs -f

.PHONY: up down restart build logs shell-backend

# Запуск всего
up:
	$(DC) up -d

# Остановка
down:
	$(DC) down

# Рестарт
restart: down up

# Принудительная пересборка локально
build:
	$(DC) build

# Смотреть логи
logs:
	$(LOGS)

# Зайти в консоль бэкенда
shell-backend:
	$(DC) exec backend /bin/bash

# Запустить тесты
test:
	$(DC) exec backend pytest