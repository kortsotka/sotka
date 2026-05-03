from django.contrib.auth.backends import ModelBackend
from django.db.models import Q
from .models import CustomUser


class PhoneOrUsernameBackend(ModelBackend):
    """Аутентификация по номеру телефона ИЛИ логину"""
    
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        
        try:
            # Ищем пользователя по логину ИЛИ телефону
            user = CustomUser.objects.get(
                Q(username=username) | Q(phone_number=username)
            )
            
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        except CustomUser.DoesNotExist:
            return None
        
        return None
    
    def get_user(self, user_id):
        try:
            return CustomUser.objects.get(pk=user_id)
        except CustomUser.DoesNotExist:
            return None