import logging
from celery import shared_task
from django.utils import timezone
from notifications.models import Notification
from notifications.services import (
    send_email_notification,
    send_sms_notification,
    send_telegram_notification
)

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_notification_task(self, notification_id):
    try:
        notification = Notification.objects.get(pk=notification_id)
    except Notification.DoesNotExist:
        logger.error(f"Notification with id {notification_id} does not exist")
        return
    
    user = notification.user
    fallback_order = []
    
    # Determine notification order based on user preferences
    if notification.notification_type:
        # If type is specified, try it first
        fallback_order.append(notification.notification_type)
    
    # Add other preferred methods
    if user.prefer_email and 'email' not in fallback_order:
        fallback_order.append('email')
    if user.prefer_sms and 'sms' not in fallback_order:
        fallback_order.append('sms')
    if user.prefer_telegram and 'telegram' not in fallback_order:
        fallback_order.append('telegram')
    
    # If no preferences, use default order
    if not fallback_order:
        fallback_order = ['email', 'sms', 'telegram']
    
    last_error = None
    success = False
    
    for method in fallback_order:
        try:
            if method == 'email':
                send_email_notification(notification)
            elif method == 'sms':
                send_sms_notification(notification)
            elif method == 'telegram':
                send_telegram_notification(notification)
            
            success = True
            break
        except Exception as e:
            last_error = str(e)
            logger.error(
                f"Failed to send {method} notification to {user}: {str(e)}"
            )
            continue
    
    if success:
        notification.mark_as_sent()
    else:
        notification.mark_as_failed(last_error)
        self.retry(exc=Exception(last_error))