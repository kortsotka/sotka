from django.db import models
from django.utils import timezone
from users.models import CustomUser


class GymVisit(models.Model):
    VISIT_AREA_CHOICES = [
        ('gym', 'Тренажерный зал'),
        ('fitness', 'Фитнес зал'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='visits', verbose_name='Клиент')
    entry_time = models.DateTimeField(default=timezone.now, verbose_name='Время входа')
    exit_time = models.DateTimeField(null=True, blank=True, verbose_name='Время выхода')
    visit_area = models.CharField(max_length=20, choices=VISIT_AREA_CHOICES, default='gym', verbose_name='Зона посещения')
    marked_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name='marked_entries', verbose_name='Отметил вход')
    exit_marked_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='marked_exits', verbose_name='Отметил выход')
    
    class Meta:
        verbose_name = 'Посещение'
        verbose_name_plural = 'Посещения'
        ordering = ['-entry_time']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.entry_time.strftime('%d.%m.%Y %H:%M')}"
    
    def get_duration(self):
        if self.exit_time:
            duration = self.exit_time - self.entry_time
            hours = duration.seconds // 3600
            minutes = (duration.seconds % 3600) // 60
            return f"{hours}ч {minutes}мин"
        return "В зале"


class GymInfo(models.Model):
    name = models.CharField(max_length=200, default='SOTKA', verbose_name='Название')
    slogan = models.CharField(max_length=300, default='Дойди до предела своих возможностей', verbose_name='Слоган')
    address = models.TextField(verbose_name='Адрес')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    email = models.EmailField(verbose_name='Email')
    working_hours = models.TextField(verbose_name='Режим работы')
    description = models.TextField(verbose_name='Описание')
    
    # Главное фото
    main_image = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Главное фото (hero)')
    
    # Фото зон
    image_1 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Тренажерный зал - фото 1')
    image_2 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Свободные веса - фото 1')
    image_3 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Кардио зона - фото 1')
    image_4 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Фитнес зал - фото 1')
    
    # Доп фото зон
    gym_photo_2 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Тренажерный зал - фото 2')
    gym_photo_3 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Тренажерный зал - фото 3')
    gym_photo_4 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Тренажерный зал - фото 4')
    
    weights_photo_2 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Свободные веса - фото 2')
    weights_photo_3 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Свободные веса - фото 3')
    
    cardio_photo_2 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Кардио зона - фото 2')
    cardio_photo_3 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Кардио зона - фото 3')
    
    fitness_photo_2 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Фитнес зал - фото 2')
    fitness_photo_3 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Фитнес зал - фото 3')
    
    # Ресепшен
    reception_photo_1 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Ресепшен - фото 1')
    reception_photo_2 = models.ImageField(upload_to='gym/', null=True, blank=True, verbose_name='Ресепшен - фото 2')
    
    # Фото для слоганов
    slogan_image_1 = models.ImageField(upload_to='gym/slogans/', null=True, blank=True, verbose_name='Фото слогана 1 (Предел)')
    slogan_image_2 = models.ImageField(upload_to='gym/slogans/', null=True, blank=True, verbose_name='Фото слогана 2 (Первый шаг)')
    slogan_image_3 = models.ImageField(upload_to='gym/slogans/', null=True, blank=True, verbose_name='Фото слогана 3 (Жми сотку)')
    slogan_image_4 = models.ImageField(upload_to='gym/slogans/', null=True, blank=True, verbose_name='Фото слогана 4 (Результат)')
    slogan_image_5 = models.ImageField(upload_to='gym/slogans/', null=True, blank=True, verbose_name='Фото слогана 5 (Сила)')
    
    # Слоганы
    slogan_1 = models.CharField(max_length=300, default='SOTKA: Дойди до предела своих возможностей', verbose_name='Слоган 1')
    slogan_2 = models.CharField(max_length=300, default='SOTKA — твой первый шаг к заветной сотне', verbose_name='Слоган 2')
    slogan_3 = models.CharField(max_length=300, default='Не будь тряпкой. Жми сотку', verbose_name='Слоган 3')
    slogan_4 = models.CharField(max_length=300, default='SOTKA: На сто процентов твой результат', verbose_name='Слоган 4')
    slogan_5 = models.CharField(max_length=300, default='SOTKA — где слабость превращается в силу. На все сто', verbose_name='Слоган 5')
    
    class Meta:
        verbose_name = 'Информация о зале'
        verbose_name_plural = 'Информация о зале'
    
    def __str__(self):
        return self.name