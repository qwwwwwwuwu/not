import logging
from django.conf import settings
from django.core.mail import send_mail
from twilio.rest import Client
from telegram import Bot
from telegram.error import TelegramError

logger = logging.getLogger(__name__)


def send_email_notification(notification):
    user = notification.user
    
    if not user.email:
        raise ValueError("User does not have an email address")
    
    try:
        send_mail(
            subject=notification.subject,
            message=notification.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False
        )
        logger.info(f"Email notification sent to {user.email}")
    except Exception as e:
        logger.error(f"Failed to send email to {user.email}: {str(e)}")
        raise


def send_sms_notification(notification):
    user = notification.user
    
    if not user.phone_number:
        raise ValueError("User does not have a phone number")
    
    if not all([settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN, settings.TWILIO_PHONE_NUMBER]):
        raise ValueError("Twilio credentials are not configured")
    
    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=f"{notification.subject}\n\n{notification.message}",
            from_=settings.TWILIO_PHONE_NUMBER,
            to=user.phone_number
        )
        
        logger.info(f"SMS notification sent to {user.phone_number}. Message SID: {message.sid}")
    except Exception as e:
        logger.error(f"Failed to send SMS to {user.phone_number}: {str(e)}")
        raise


def send_telegram_notification(notification):
    user = notification.user
    
    if not user.telegram_chat_id:
        raise ValueError("User does not have a Telegram chat ID")
    
    if not settings.TELEGRAM_BOT_TOKEN:
        raise ValueError("Telegram bot token is not configured")
    
    try:
        bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
        message = f"*{notification.subject}*\n\n{notification.message}"
        bot.send_message(
            chat_id=user.telegram_chat_id,
            text=message,
            parse_mode='Markdown'
        )
        logger.info(f"Telegram notification sent to {user.telegram_chat_id}")
    except TelegramError as e:
        logger.error(f"Failed to send Telegram message to {user.telegram_chat_id}: {str(e)}")
        raise