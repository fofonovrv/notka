from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

class User(AbstractUser):
    id = models.AutoField(primary_key=True, verbose_name=_('ID'))
    telegram_id = models.CharField(
        max_length=64, blank=True, null=True, unique=True, verbose_name=_('Telegram ID')
    )
    username = models.CharField(
        unique=True, max_length=150, verbose_name=_('Username')
    )
    last_name = models.CharField(
        max_length=150, blank=True, null=True, verbose_name=_('Last name')
    )
    first_name = models.CharField(
        max_length=150, blank=True, null=True, verbose_name=_('First name')
    )
    password = models.CharField(
        max_length=128, blank=True, null=True, verbose_name=_('Password')
    )
    phone = models.CharField(
        max_length=20, blank=True, null=True, verbose_name=_('Phone')
    )
    # avatar = models.ImageField(
    #     upload_to='avatars/', blank=True, null=True, verbose_name=_('Avatar')
    # )
    email = models.EmailField(
        max_length=254, blank=True, null=True, verbose_name=_('Email address')
    )
    date_joined = models.DateTimeField(
        auto_now_add=True, verbose_name=_('Date joined')
    )
    is_active = models.BooleanField(
        default=True, verbose_name=_('Active')
    )
    is_staff = models.BooleanField(
        default=False, verbose_name=_('Staff status')
    )

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-date_joined']

    def __str__(self):
        full_name = f"{self.first_name or ''} {self.last_name or ''}".strip()
        return full_name or self.username or str(self.telegram_id) or str(self.id)

    #def get_avatar_url(self):
        #if self.avatar: # type: ignore
            #return self.avatar.url # type: ignore
        #return settings.STATIC_URL + 'avatar.png'
