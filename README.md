Сервис для надежной отправки уведомлений через:

Email

SMS (через Twilio)

Telegram

с автоматическим переключением на альтернативный канал при неудаче.


 Установка
bash
# 1. Клонировать репозиторий
git clone https://github.com/not.git
cd notification_service

# 2. Настройка окружения
Заполнить SECRET_KEY, TWILIO_* и TELEGRAM_BOT_TOKEN в .env

# 3. Запуск
docker-compose up -d --build

# 4. Миграции
docker-compose exec web python manage.py migrate

# 5. Создать админа
docker-compose exec web python manage.py createsuperuser



Доступные интерфейсы

Django Admin	http://localhost:8000/admin	
RabbitMQ Management	http://localhost:15672	
API Docs	http://localhost:8000/api/	

6. API Endpoints
Отправка уведомления:


POST /api/notifications/
Content-Type: application/json

{
  "user_id": 1,
  "subject": "Важное уведомление",
  "message": "Тестовое сообщение",
  "notification_type": "email"
}
