#!/bin/bash

PROJECT_DIR="/opt/notka"
LOG_FILE="$PROJECT_DIR/logs/deploy.log"
BRANCH="main"

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

cd "$PROJECT_DIR" || { log "ОШИБКА: Директория $PROJECT_DIR не найдена!"; exit 1; }

git fetch origin "$BRANCH" > /dev/null 2>&1

# Получаем хэши локального и удаленного коммитов
LOCAL_COMMIT=$(git rev-parse HEAD)
REMOTE_COMMIT=$(git rev-parse origin/"$BRANCH")

if [ "$LOCAL_COMMIT" != "$REMOTE_COMMIT" ]; then
    log "Обнаружены изменения! Локальный коммит: ${LOCAL_COMMIT:0:7}, Удаленный: ${REMOTE_COMMIT:0:7}"
    
    log "Синхронизация файлов из Git..."
    git reset --hard origin/"$BRANCH" >> "$LOG_FILE" 2>&1
    
    log "Скачивание новых Docker-образов..."
    docker compose pull >> "$LOG_FILE" 2>&1
    
    log "Перезапуск контейнеров..."
    docker compose up -d >> "$LOG_FILE" 2>&1
    
    log "Очистка старых образов..."
    docker image prune -af >> "$LOG_FILE" 2>&1
    
    log "✅ Деплой успешно завершен. Текущий коммит: ${REMOTE_COMMIT:0:7}."
else
    # log "Обновлений нет. Ждем..."
    pass
fi