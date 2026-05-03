import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sotka_project.settings')
django.setup()

from content.models import VideoContent

# Очищаем старые
VideoContent.objects.all().delete()

videos = [
    {
        'title': 'Жим штанги лежа — техника выполнения',
        'description': 'Правильная техника жима штанги лежа для развития грудных мышц. Советы от профессионалов.',
        'muscle_group': 'chest',
        'video_url': 'https://rutube.ru/video/9e4b3c6a8f2b1d5e4a7c9b8d0f1e2a3b/',
    },
    {
        'title': 'Становая тяга — база пауэрлифтинга',
        'description': 'Классическая становая тяга. Основа силовых тренировок и пауэрлифтинга.',
        'muscle_group': 'back',
        'video_url': 'https://rutube.ru/video/7d2a1f5c9b8e4d6a3c0f2e7b5d8a1c9/',
    },
    {
        'title': 'Приседания со штангой для мощных ног',
        'description': 'Техника приседаний для развития силы и массы ног. Базовое упражнение.',
        'muscle_group': 'legs',
        'video_url': 'https://rutube.ru/video/3f6b9c2e5a8d1f4c7b0e3a6d9f2c5b8/',
    },
    {
        'title': 'Подъем штанги на бицепс',
        'description': 'Изолированное упражнение для развития бицепса. Правильная техника и ошибки.',
        'muscle_group': 'arms',
        'video_url': 'https://rutube.ru/video/5a8d2e7b0c3f6a9d2e5b8c1f4a7d0e3/',
    },
    {
        'title': 'Жим гантелей на плечи',
        'description': 'Упражнение для развития дельтовидных мышц. Сильные и широкие плечи.',
        'muscle_group': 'shoulders',
        'video_url': 'https://rutube.ru/video/1c4f7a0d3e6b9c2f5a8d1e4b7c0f3a6/',
    },
    {
        'title': 'Скручивания на пресс',
        'description': 'Эффективные упражнения для развития мышц пресса. Кубики за 30 дней.',
        'muscle_group': 'abs',
        'video_url': 'https://rutube.ru/video/8b1e4d7a0c3f6b9e2d5a8c1f4e7b0d3/',
    },
    {
        'title': 'Комплекс на все тело за 30 минут',
        'description': 'Тренировка Full Body для начинающих и опытных. Все группы мышц за одну тренировку.',
        'muscle_group': 'full_body',
        'video_url': 'https://rutube.ru/video/2d5a8b1e4f7c0a3d6b9e2f5c8a1d4e7/',
    },
    {
        'title': 'Жим ногами в тренажере',
        'description': 'Безопасная альтернатива приседаниям для развития мышц ног.',
        'muscle_group': 'legs',
        'video_url': 'https://rutube.ru/video/4e7b0d3a6f9c2e5b8d1a4f7c0e3b6d9/',
    },
]

for data in videos:
    VideoContent.objects.create(**data)
    print(f'✅ Создано видео: {data["title"]}')

print(f'\n🎥 Всего создано видео: {VideoContent.objects.count()}')
print('\n⚠️ Замените ссылки на реальные видео с Rutube, YouTube или VK Video через админку!')