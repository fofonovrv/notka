from django.shortcuts import render
from apps.notes.models import Note
from apps.users.models import User
from asgiref.sync import sync_to_async

def get_dashboard_data():
    """Чистая синхронная функция для работы с ORM и связями."""
    # Получаем данные со всеми связями сразу
    notes = list(Note.objects.filter(
        user__username='admin', 
        is_archived=False
    ).prefetch_related('tags').order_by('-created_at')[:15])
    
    stats = {
        'notes': Note.objects.count(),
        'users': User.objects.count(),
    }
    return notes, stats

async def home(request):
    notes_list, stats = await sync_to_async(get_dashboard_data)()
    
    return render(request, 'main/home.html', {
        'notes': notes_list,
        'stats': stats
    })