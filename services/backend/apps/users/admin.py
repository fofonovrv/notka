from django.contrib import admin
from .models import User
from django.utils.html import format_html
from django.contrib import admin
from utils.rabbitmq_publisher import RabbitMQPublisher
import asyncio

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'username', 'first_name', 'last_name', 'telegram_id', 'phone', 'email', 'is_active', 'is_staff', 'date_joined', )
    list_filter = ('is_active', 'is_staff', 'date_joined')
    search_fields = ('username', 'first_name', 'last_name', 'telegram_id', 'phone', 'email')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined',)

    #def avatar_tag(self, obj):
    #    return format_html('<img src="{}" width="50"/>', obj.get_avatar_url())
    #avatar_tag.short_description = "Avatar"




@admin.action(description="Отправить сообщение в Telegram")
def send_telegram_notification(modeladmin, request, queryset):
    for user in queryset:
        if user.telegram_id:
            payload = {
                "telegram_id": user.telegram_id,
                "text": "Администратор Notka просит вас заглянуть в личный кабинет!"
            }
            RabbitMQPublisher.publish_message_sync(
                queue_name="outbound_telegram_messages", 
                message=payload
            )