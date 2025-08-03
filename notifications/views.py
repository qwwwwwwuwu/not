from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from notifications.models import Notification
from notifications.serializers import (
    NotificationSerializer,
    CreateNotificationSerializer
)
from notifications.tasks import send_notification_task
from users.models import User


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = CreateNotificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = User.objects.get(pk=serializer.validated_data['user_id'])
        notification_type = serializer.validated_data.get('notification_type')
        
        # Create notification record
        notification = Notification.objects.create(
            user=user,
            subject=serializer.validated_data['subject'],
            message=serializer.validated_data['message'],
            notification_type=notification_type or Notification.NotificationType.EMAIL
        )
        
        # Trigger async task
        send_notification_task.delay(notification.id)
        
        return Response(
            NotificationSerializer(notification).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        serializer = CreateNotificationSerializer(
            data=request.data,
            many=True
        )
        serializer.is_valid(raise_exception=True)
        
        notifications = []
        for data in serializer.validated_data:
            user = User.objects.get(pk=data['user_id'])
            notification_type = data.get('notification_type')
            
            notification = Notification.objects.create(
                user=user,
                subject=data['subject'],
                message=data['message'],
                notification_type=notification_type or Notification.NotificationType.EMAIL
            )
            
            send_notification_task.delay(notification.id)
            notifications.append(notification)
        
        return Response(
            NotificationSerializer(notifications, many=True).data,
            status=status.HTTP_201_CREATED
        )