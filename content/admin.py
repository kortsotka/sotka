from django.contrib import admin
from .models import VideoContent, PhotoContent, ExercisePhoto, NutritionArticle, Recipe, SportsNutrition


class ExercisePhotoInline(admin.TabularInline):
    model = ExercisePhoto
    extra = 1
    fields = ('image', 'title', 'order')


@admin.register(VideoContent)
class VideoContentAdmin(admin.ModelAdmin):
    list_display = ['title', 'muscle_group', 'created_at']
    list_filter = ['muscle_group']
    search_fields = ['title', 'description']
    fieldsets = (
        ('Основное', {'fields': ('title', 'description', 'muscle_group')}),
        ('Медиа', {'fields': ('video_url', 'thumbnail'), 'description': 'Ссылка на видео (YouTube, Rutube, VK Video)'}),
    )


@admin.register(PhotoContent)
class PhotoContentAdmin(admin.ModelAdmin):
    list_display = ['title', 'exercise_name', 'muscle_group', 'created_at']
    search_fields = ['title', 'exercise_name']
    list_filter = ['muscle_group']
    inlines = [ExercisePhotoInline]
    fieldsets = (
        ('Основное', {'fields': ('title', 'exercise_name', 'muscle_group', 'description')}),
        ('Основное фото', {'fields': ('image',), 'description': 'Главное фото упражнения'}),
    )


@admin.register(NutritionArticle)
class NutritionArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_at']
    search_fields = ['title', 'content']


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ['title', 'meal_type', 'goal', 'calories', 'cooking_time', 'is_approved']
    list_filter = ['meal_type', 'goal', 'is_approved']
    search_fields = ['title', 'description']
    list_editable = ['is_approved']


@admin.register(SportsNutrition)
class SportsNutritionAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'is_approved', 'created_at']
    list_filter = ['category', 'is_approved']
    search_fields = ['title', 'description']
    list_editable = ['is_approved']