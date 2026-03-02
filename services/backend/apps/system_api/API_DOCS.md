#  API Документация Notka

Данная документация описывает способы взаимодействия с бэкендом через **REST API** (синхронно) и **RabbitMQ** (асинхронно).

## Базовые настройки

- **REST API Root:** `http://127.0.0.1:9080/api/` (через Nginx)
- **Swagger UI:** `/api/docs`
- **Redoc:** `/api/redoc`
    

---

## 1. Способы авторизации

### 1.1 JWT (для Web-интерфейса)

Используется стандартный механизм Access/Refresh токенов.
- **Заголовок:** `Authorization: Bearer <JWT_ACCESS_TOKEN>`
**Получение токена:**

`POST /api/auth/token/`

```JSON
{
  "username": "admin",
  "password": "password123"
}
```

### 1.2 Service Token (для Bot → Backend)

Используется для межсервисного взаимодействия. Токены задаются в `settings.py` (переменная `API_TOKENS`).

- **Заголовок:** `Authorization: Bearer <SERVICE_TOKEN>`
    

---

##  2. Управление пользователями (System API)

### 2.1 Регистрация/Получение данных (Handshake)

`POST /api/user/`

- **Auth:** Service Token Required
- **Описание:** Бот использует этот метод при команде `/start`. Если пользователя нет, он создается.

**Request Body:**


```JSON
{
  "telegram_id": 12345678,
  "username": "ivan_ivanov",
  "first_name": "Ivan",
  "last_name": "Ivanov"
}
```

### 2.2 Проверка текущего сеанса (Who Am I)

`GET /api/ami/`

- **Auth:** JWT Required

---

##  3. Заметки (Notes API)

### 3.1 Получение списка (Web)

`GET /api/notes/`

- **Auth:** JWT Required
- **Описание:** Возвращает последние заметки авторизованного пользователя.
    

### 3.2 Получение списка (Bot)

`GET /api/notes/by_tg/{tg_id}/`

- **Auth:** Service Token Required
- **Описание:** Позволяет боту получить заметки пользователя без JWT-авторизации.
    

### 3.3 Редактирование заметки

`PATCH /api/notes/{note_id}/`

- **Auth:** JWT or Service Token
- **Body:** `{ "content": "New text", "is_favorite": true }`
    

---

##  4. Асинхронный интерфейс (RabbitMQ)

notka использует событийно-ориентированный подход для операций записи, чтобы обеспечить отказоустойчивость.

###  Очередь: `inbound_notes`

**Направление:** Bot → Backend
**Задача:** Создание новой заметки.
**Payload Structure:**


```JSON
{
  "telegram_id": 12345678,
  "text": "Купить молоко и хлеб",
  "type": "TEXT" 
}
```

_Примечание: поле `type` может принимать значения `TEXT`, `VOICE`, `IMAGE`._

###  Очередь: `outbound_messages`

**Направление:** Backend → Bot
**Задача:** Уведомление пользователя о результате обработки.
**Payload Structure:**


```JSON
{
  "telegram_id": 12345678,
  "text": "✅ Нотка записала: Купить молоко...",
  "action": "note_created_success",
  "note_id": 42
}
```

_Действия (`action`):_

- `note_created_success`: Заметка сохранена.    
- `note_created_error`: Ошибка валидации или БД.
- `reminder_trigger`: Сработало напоминание по времени.
    

---

##  5. Обработка ошибок

Система гарантирует возврат ошибок в формате JSON.

|**Код**|**Описание**|**Причина**|
|---|---|---|
|**401**|Unauthorized|Неверный JWT или Service Token|
|**403**|Forbidden|Попытка доступа к чужой заметке|
|**404**|Not Found|Заметка или Пользователь не найдены|
|**422**|Unprocessable Entity|Ошибка валидации Pydantic/Ninja|

**Пример ошибки:**

```JSON
{
  "detail": "Недействительный токен API"
}
```

---

##  Примечания для разработчика

1. **Idempotency:** Повторная отправка сообщения в RabbitMQ с тем же контентом создаст новую заметку (на текущем этапе).
2. **CORS:** Нас�