from django.contrib import admin
from django.utils.html import format_html
from .models import GymVisit, GymInfo


class GymVisitAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'entry_time', 'exit_time', 'visit_area', 'get_status']
    list_filter = ['visit_area', 'entry_time']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'user__phone_number']
    date_hierarchy = 'entry_time'
    
    def get_status(self, obj):
        if obj.exit_time:
            return format_html('<span style="color:#28a745;">✓ Завершено</span>')
        return format_html('<span style="color:#ffc107;">● Активно</span>')
    get_status.short_description = 'Статус'


class GymInfoAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'slogan', 'address', 'phone', 'email', 'working_hours', 'description')
        }),
        ('Главное фото (Hero)', {
            'fields': ('main_image',),
            'description': 'Отображается в hero-секции на главной странице'
        }),
        ('🏋️ Тренажерный зал', {
            'fields': ('image_1', 'gym_photo_2', 'gym_photo_3', 'gym_photo_4'),
            'description': 'Фотографии тренажерного зала (до 4 фото). Нажмите "Выберите файл" для загрузки.'
        }),
        ('💪 Свободные веса', {
            'fields': ('image_2', 'weights_photo_2', 'weights_photo_3'),
            'description': 'Фотографии зоны свободных весов (до 3 фото)'
        }),
        ('🏃 Кардио зона', {
            'fields': ('image_3', 'cardio_photo_2', 'cardio_photo_3'),
            'description': 'Фотографии кардио зоны (до 3 фото)'
        }),
        ('🧘 Фитнес зал', {
            'fields': ('image_4', 'fitness_photo_2', 'fitness_photo_3'),
            'description': 'Фотографии фитнес зала (до 3 фото)'
        }),
        ('🛎️ Ресепшен', {
            'fields': ('reception_photo_1', 'reception_photo_2'),
            'description': 'Фотографии зоны ресепшена (до 2 фото)'
        }),
        ('🖼️ Фото для слоганов', {
            'fields': ('slogan_image_1', 'slogan_image_2', 'slogan_image_3', 'slogan_image_4', 'slogan_image_5'),
            'description': 'Загрузите изображения для слоганов (круглые фото)'
        }),
        ('📝 Слоганы', {
            'fields': ('slogan_1', 'slogan_2', 'slogan_3', 'slogan_4', 'slogan_5'),
            'description': 'Тексты мотивационных слоганов на главной странице'
        }),
    )
    
    def has_add_permission(self, request):
        if GymInfo.objects.exists():
            return False
        return True
    
    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(GymVisit, GymVisitAdmin)
admin.site.register(GymInfo, GymInfoAdmin)