from django.contrib import admin
from .models import Note, Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "color")


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "short_content",
        "note_type",
        "is_favorite",
        "created_at",
    )
    list_filter = ("note_type", "is_favorite", "is_archived", "created_at")
    search_fields = ("content", "title", "user__username")
    list_editable = ("is_favorite",)

    def short_content(self, obj):
        return obj.content[:50] + "..." if len(obj.content) > 50 else obj.content

    short_content.short_description = "Текст"
