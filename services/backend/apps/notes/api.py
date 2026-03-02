from typing import List, Optional
from datetime import datetime
from ninja import Router, Schema
from django.shortcuts import get_object_or_404
from .models import Note
from apps.users.models import User
from .services import NoteService
from ninja_jwt.authentication import JWTAuth
from asgiref.sync import sync_to_async

router = Router()

# --- Схемы данных ---

class NoteOut(Schema):
    id: int
    content: str
    note_type: str
    is_favorite: bool
    created_at: datetime  # Ninja сама сериализует datetime в ISO строку

class NoteIn(Schema):
    telegram_id: int
    text: str
    note_type: str = "TEXT"

class NotePatchIn(Schema):
    content: Optional[str] = None
    is_favorite: Optional[bool] = None
    is_archived: Optional[bool] = None

# --- Эндпоинты ---

@router.post("/", response={201: NoteOut, 400: dict})
async def create_note(request, data: NoteIn):
    """Создание заметки от бота (через HTTP)"""
    # 1. Ищем пользователя асинхронно
    user = await User.objects.filter(telegram_id=data.telegram_id).afirst()
    
    if not user:
        return 400, {"error": "Пользователь не зарегистрирован в системе"}

    # 2. Создаем заметку через сервис (если он асинхронный) или напрямую
    # Используем acreate для полной асинхронности Django
    note = await Note.objects.acreate(
        user=user,
        content=data.text,
        note_type=data.note_type
    )

    # 3. Здесь в будущем будет вызов Celery для фоновой магии
    # process_tags_task.delay(note.id)

    return 201, note

@router.get("/", response=List[NoteOut], auth=JWTAuth())
async def list_notes(request):
    """Список заметок текущего пользователя (для веба с JWT)"""
    # Использование .all() с async требует итерации
    return [n async for n in Note.objects.filter(user=request.user, is_archived=False)]

@router.get("/by_tg/{tg_id}/", response=List[NoteOut])
async def list_notes_by_tg(request, tg_id: int):
    """Список заметок для бота (через telegram_id)"""
    return [n async for n in Note.objects.filter(user__telegram_id=tg_id, is_archived=False)]

@router.patch("/{note_id}/", response=NoteOut, auth=JWTAuth())
async def update_note(request, note_id: int, data: NotePatchIn):
    # Если NoteService.update_note еще синхронный, оберни его в sync_to_async
    return await NoteService.update_note(note_id, request.user, **data.dict(exclude_none=True))

@router.delete("/{note_id}/")
async def delete_note(request, note_id: int):
    note = await Note.objects.aget(id=note_id)
    await note.adelete()
    return {"success": True}