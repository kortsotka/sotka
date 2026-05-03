from django.db import models


class VideoContent(models.Model):
    MUSCLE_GROUP_CHOICES = [
        ('chest', 'Грудь'),
        ('back', 'Спина'),
        ('legs', 'Ноги'),
        ('arms', 'Руки'),
        ('shoulders', 'Плечи'),
        ('abs', 'Пресс'),
        ('full_body', 'Все тело'),
    ]
    
    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    muscle_group = models.CharField(max_length=20, choices=MUSCLE_GROUP_CHOICES, verbose_name='Группа мышц')
    video_url = models.URLField(verbose_name='Ссылка на видео')
    thumbnail = models.ImageField(upload_to='videos/thumbnails/', null=True, blank=True, verbose_name='Превью')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    
    class Meta:
        verbose_name = 'Видео'
        verbose_name_plural = 'Видео'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class PhotoContent(models.Model):
    MUSCLE_GROUP_CHOICES = [
        ('chest', 'Грудь'),
        ('back', 'Спина'),
        ('legs', 'Ноги'),
        ('arms', 'Руки'),
        ('shoulders', 'Плечи'),
        ('abs', 'Пресс'),
        ('full_body', 'Все тело'),
    ]
    
    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    exercise_name = models.CharField(max_length=200, verbose_name='Название упражнения')
    muscle_group = models.CharField(max_length=20, choices=MUSCLE_GROUP_CHOICES, default='chest', verbose_name='Группа мышц')
    image = models.ImageField(upload_to='photos/', null=True, blank=True, verbose_name='Основное фото')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    
    class Meta:
        verbose_name = 'Фото'
        verbose_name_plural = 'Фото'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class ExercisePhoto(models.Model):
    """Дополнительные фото для упражнения"""
    photo_content = models.ForeignKey(PhotoContent, on_delete=models.CASCADE, related_name='exercise_photos', verbose_name='Упражнение')
    image = models.ImageField(upload_to='photos/exercises/', verbose_name='Фото')
    title = models.CharField(max_length=200, blank=True, verbose_name='Подпись')
    order = models.IntegerField(default=0, verbose_name='Порядок')
    
    class Meta:
        verbose_name = 'Дополнительное фото'
        verbose_name_plural = 'Дополнительные фото'
        ordering = ['order']
    
    def __str__(self):
        return f"{self.photo_content.exercise_name} - фото {self.order}"


class NutritionArticle(models.Model):
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    content = models.TextField(verbose_name='Содержание')
    image = models.ImageField(upload_to='nutrition/', null=True, blank=True, verbose_name='Изображение')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата публикации')
    
    class Meta:
        verbose_name = 'Статья о питании'
        verbose_name_plural = 'Статьи о питании'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Recipe(models.Model):
    MEAL_TYPE_CHOICES = [
        ('breakfast', 'Завтрак'),
        ('lunch', 'Обед'),
        ('dinner', 'Ужин'),
        ('snack', 'Перекус'),
        ('dessert', 'Десерт'),
        ('drink', 'Напиток'),
    ]
    
    GOAL_CHOICES = [
        ('all', 'Для всех'),
        ('lose', 'Похудение'),
        ('gain', 'Набор массы'),
        ('maintain', 'Поддержание'),
    ]
    
    title = models.CharField(max_length=300, verbose_name='Название блюда')
    description = models.TextField(verbose_name='Краткое описание')
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES, verbose_name='Тип приема пищи')
    goal = models.CharField(max_length=20, choices=GOAL_CHOICES, default='all', verbose_name='Цель')
    calories = models.IntegerField(verbose_name='Калорийность (ккал)')
    protein = models.DecimalField(max_digits=6, decimal_places=1, verbose_name='Белки (г)')
    fat = models.DecimalField(max_digits=6, decimal_places=1, verbose_name='Жиры (г)')
    carbs = models.DecimalField(max_digits=6, decimal_places=1, verbose_name='Углеводы (г)')
    cooking_time = models.IntegerField(verbose_name='Время приготовления (мин)')
    servings = models.IntegerField(default=1, verbose_name='Порций')
    ingredients = models.TextField(verbose_name='Ингредиенты')
    instructions = models.TextField(verbose_name='Инструкция приготовления')
    image = models.ImageField(upload_to='recipes/', null=True, blank=True, verbose_name='Фото блюда')
    is_approved = models.BooleanField(default=True, verbose_name='Одобрено')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    
    class Meta:
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.calories} ккал)"


class SportsNutrition(models.Model):
    CATEGORY_CHOICES = [
        ('protein', 'Протеин'),
        ('creatine', 'Креатин'),
        ('bcaa', 'BCAA / Аминокислоты'),
        ('preworkout', 'Предтренировочный комплекс'),
        ('vitamins', 'Витамины и минералы'),
        ('fat_burner', 'Жиросжигатели'),
        ('other', 'Другое'),
    ]
    
    title = models.CharField(max_length=300, verbose_name='Название')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, verbose_name='Категория')
    description = models.TextField(verbose_name='Описание')
    benefits = models.TextField(verbose_name='Преимущества и эффект')
    how_to_use = models.TextField(verbose_name='Как принимать')
    dosage = models.CharField(max_length=300, verbose_name='Дозировка')
    side_effects = models.TextField(blank=True, verbose_name='Побочные эффекты')
    price_range = models.CharField(max_length=100, blank=True, verbose_name='Примерная цена')
    image = models.ImageField(upload_to='sports_nutrition/', null=True, blank=True, verbose_name='Изображение')
    is_approved = models.BooleanField(default=True, verbose_name='Одобрено')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    
    class Meta:
        verbose_name = 'Спортивное питание'
        verbose_name_plural = 'Спортивное питание'
        ordering = ['category', 'title']
    
    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"