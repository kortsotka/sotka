from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = [
        ('client', 'Клиент'),
        ('reception', 'Ресепшен'),
        ('instructor', 'Инструктор'),
        ('trainer', 'Тренер'),
        ('athlete', 'Спортсмен'),
        ('employee', 'Сотрудник'),
        ('admin', 'Администратор'),
    ]
    
    CLIENT_CATEGORY_CHOICES = [
        ('adult', 'Взрослый'),
        ('student', 'Студент'),
        ('schoolchild', 'Школьник'),
        ('pensioner', 'Пенсионер'),
        ('disabled', 'Инвалид'),
    ]
    
    phone_number = models.CharField(max_length=15, unique=True, verbose_name='Номер телефона')
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='client', verbose_name='Тип пользователя')
    client_category = models.CharField(max_length=20, choices=CLIENT_CATEGORY_CHOICES, null=True, blank=True, verbose_name='Категория клиента')
    email = models.EmailField(unique=True, verbose_name='Email')
    middle_name = models.CharField(max_length=150, blank=True, verbose_name='Отчество')
    birth_date = models.DateField(null=True, blank=True, verbose_name='Дата рождения')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='Аватар')
    notes = models.TextField(blank=True, verbose_name='Примечания')
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.username} - {self.get_user_type_display()}"
    
    def get_full_name(self):
        parts = []
        if self.last_name:
            parts.append(self.last_name)
        if self.first_name:
            parts.append(self.first_name)
        if self.middle_name:
            parts.append(self.middle_name)
        if parts:
            return ' '.join(parts)
        return self.username
    
    def get_short_name(self):
        if self.last_name and self.first_name:
            initials = f"{self.last_name} {self.first_name[0]}."
            if self.middle_name:
                initials += f" {self.middle_name[0]}."
            return initials
        return self.username
    
    def get_avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return '/media/avatars/default.png'


class MembershipTemplate(models.Model):
    MEMBERSHIP_TYPE_CHOICES = [
        ('free', 'Бесплатное посещение'),
        ('single', 'Разовое посещение'),
        ('3_visits', '3 посещения'),
        ('6_visits', '6 посещений'),
        ('12_visits', '12 посещений'),
        ('24_visits', '24 посещения'),
    ]
    
    name = models.CharField(max_length=200, verbose_name='Название')
    membership_type = models.CharField(max_length=20, choices=MEMBERSHIP_TYPE_CHOICES, unique=True, verbose_name='Тип абонемента')
    visits_count = models.IntegerField(default=1, verbose_name='Количество посещений')
    duration_days = models.IntegerField(default=60, verbose_name='Срок действия (дней)')
    price_adult = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Цена взрослый')
    price_student = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Цена студент')
    price_schoolchild = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Цена школьник')
    price_pensioner = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Цена пенсионер')
    price_disabled = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Цена инвалид')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    description = models.TextField(blank=True, verbose_name='Описание')
    
    class Meta:
        verbose_name = 'Шаблон абонемента'
        verbose_name_plural = 'Шаблоны абонементов'
        ordering = ['visits_count']
    
    def __str__(self):
        return f"{self.name} ({self.visits_count} пос.)"
    
    def get_price_for_category(self, category):
        prices = {
            'adult': self.price_adult,
            'student': self.price_student,
            'schoolchild': self.price_schoolchild,
            'pensioner': self.price_pensioner,
            'disabled': self.price_disabled,
        }
        return prices.get(category, self.price_adult)


class Membership(models.Model):
    MEMBERSHIP_TYPE_CHOICES = [
        ('free', 'Бесплатное посещение'),
        ('single', 'Разовое посещение'),
        ('3_visits', '3 посещения'),
        ('6_visits', '6 посещений'),
        ('12_visits', '12 посещений'),
        ('24_visits', '24 посещения'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='memberships', verbose_name='Клиент')
    membership_type = models.CharField(max_length=20, choices=MEMBERSHIP_TYPE_CHOICES, verbose_name='Тип абонемента')
    total_visits = models.IntegerField(verbose_name='Всего посещений')
    remaining_visits = models.IntegerField(verbose_name='Осталось посещений')
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата покупки')
    expiration_date = models.DateField(verbose_name='Срок действия')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    sold_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='sold_memberships', verbose_name='Продан сотрудником')
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='Цена')
    notes = models.TextField(blank=True, verbose_name='Примечания')
    
    class Meta:
        verbose_name = 'Абонемент'
        verbose_name_plural = 'Абонементы'
        ordering = ['-purchase_date']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_membership_type_display()}"