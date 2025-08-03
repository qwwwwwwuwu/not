from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    email = models.EmailField(_('email address'), unique=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    telegram_chat_id = models.CharField(max_length=50, blank=True, null=True)
    
    # Notification preferences
    prefer_email = models.BooleanField(default=True)
    prefer_sms = models.BooleanField(default=False)
    prefer_telegram = models.BooleanField(default=False)
    
    def __str__(self):
        return self.username