from rest_framework import serializers
from notifications.models import Notification
from users.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone_number', 'telegram_chat_id']


class NotificationSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'subject', 'message', 
            'notification_type', 'status', 'created_at',
            'sent_at', 'error_message'
        ]
        read_only_fields = [
            'id', 'user', 'status', 'created_at', 
            'sent_at', 'error_message'
        ]


class CreateNotificationSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    subject = serializers.CharField(max_length=255)
    message = serializers.CharField()
    notification_type = serializers.ChoiceField(
        choices=Notification.NotificationType.choices,
        required=False
    )
    
    def validate_user_id(self, value):
        from users.models import User
        try:
            User.objects.get(pk=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("User does not exist")
        return value