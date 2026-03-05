from typing import Any

from apps.users.models import User

from .models import Note


class NoteService:
    @staticmethod
    async def create_note(telegram_id: int, content: str, **kwargs: Any) -> Note:
        """Создает заметку в базе данных."""
        # Находим пользователя (используем aget для асинхронности)
        user: User = await User.objects.aget(telegram_id=str(telegram_id))

        note: Note = await Note.objects.acreate(user=user, content=content, **kwargs)
        return note

    @staticmethod
    async def update_note(note_id: int, user: User, **data: Any) -> Note:
        """Обновляет существующую заметку."""
        note: Note = await Note.objects.aget(id=note_id, user=user)
        for attr, value in data.items():
            setattr(note, attr, value)
        await note.asave()
        return note
