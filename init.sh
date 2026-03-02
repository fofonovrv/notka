#!/bin/bash
# Скрипт для первоначальной настройки директорий и прав доступа

echo "--- Проверка и настройка директорий для volumes... ---"

# --- PostgreSQL ---
# Проверяем, существует ли директория
if [ ! -d "./volumes/postgres_data" ]; then
    echo "Создаю директорию для PostgreSQL..."
    mkdir -p ./volumes/postgres_data
    # Назначаем владельцем пользователя с ID 70 (стандартный пользователь в контейнере postgres)
    sudo chown -R 70:70 ./volumes/postgres_data
    echo "Права для PostgreSQL установлены."
else
    echo "Директория для PostgreSQL уже существует."
fi

# --- Redis ---
if [ ! -d "./volumes/redis_data" ]; then
    echo "Создаю директорию для Redis..."
    mkdir -p ./volumes/redis_data
    # Назначаем владельцем пользователя с ID 999 (стандартный пользователь в контейнере redis)
    sudo chown -R 999:999 ./volumes/redis_data
    echo "Права для Redis установлены."
else
    echo "Директория для Redis уже существует."
fi

# --- Другие директории, если нужно ---
mkdir -p ./volumes/media_files
mkdir -p ./volumes/staticfiles
mkdir -p ./volumes/rabbitmq_data

echo "--- Настройка завершена! ---"