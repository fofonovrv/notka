from django.db import models
from django.conf import settings


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=7, default="#A0A0A0")

    def __str__(self):
        return f"{self.name}"


class Note(models.Model):
    class NoteType(models.TextChoices):
        TEXT = "TEXT", "Текст"
        VOICE = "VOICE", "Голос"
        IMAGE = "IMAGE", "Изображение"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='notes'
    )
    title = models.CharField(max_length=255, blank=True, verbose_name="Заголовок")
    content = models.TextField(blank=True, verbose_name="Текст заметки")
    note_type = models.CharField(
        max_length=10, choices=NoteType.choices, default=NoteType.TEXT
    )
    raw_content = models.TextField(blank=True, null=True) 
    source_file_id = models.CharField(max_length=255, blank=True, null=True)
    is_processed = models.BooleanField(default=True)

    # Организация
    tags = models.ManyToManyField(Tag, related_name="notes", blank=True)
    is_favorite = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    
    # Киллер-фича: Напоминания о заметке
    reminder_at = models.DateTimeField(null=True, blank=True)
    
    # Киллер-фича: Гео (Заметка там, где вы были)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_favorite', '-created_at']

    def __str__(self):
        return self.title or self.content[:30]