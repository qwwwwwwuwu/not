from django.db import models
from django.utils import timezone
from users.models import User


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        EMAIL = 'email', 'Email'
        SMS = 'sms', 'SMS'
        TELEGRAM = 'telegram', 'Telegram'
    
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SENT = 'sent', 'Sent'
        FAILED = 'failed', 'Failed'
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    subject = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=10,
        choices=NotificationType.choices,
        default=NotificationType.EMAIL
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return f'{self.user} - {self.subject}'
    
    def mark_as_sent(self):
        self.status = self.Status.SENT
        self.sent_at = timezone.now()
        self.save()
    
    def mark_as_failed(self, error_message):
        self.status = self.Status.FAILED
        self.error_message = error_message
        self.save()