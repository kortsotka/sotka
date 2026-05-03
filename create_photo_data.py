import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sotka_project.settings')
django.setup()

from content.models import PhotoContent

# Не удаляем старые, только если их нет
if PhotoContent.objects.count() == 0:
    photos = [
        {
            'title': 'Жим штанги лежа',
            'exercise_name': 'Жим лежа',
            'muscle_group': 'Грудь',
            'description': 'Базовое упражнение для развития грудных мышц.',
        },
        {
            'title': 'Становая тяга',
            'exercise_name': 'Становая тяга',
            'muscle_group': 'Спина',
            'description': 'Король упражнений для спины и всего тела.',
        },
        {
            'title': 'Приседания со штангой',
            'exercise_name': 'Приседания',
            'muscle_group': 'Ноги',
            'description': 'Лучшее упражнение для ног и ягодиц.',
        },
        {
            'title': 'Подъем штанги на бицепс',
            'exercise_name': 'Подъем на бицепс',
            'muscle_group': 'Руки',
            'description': 'Классика для развития бицепса.',
        },
        {
            'title': 'Жим гантелей сидя',
            'exercise_name': 'Жим гантелей',
            'muscle_group': 'Плечи',
            'description': 'Для широких и сильных плеч.',
        },
        {
            'title': 'Скручивания на пресс',
            'exercise_name': 'Скручивания',
            'muscle_group': 'Пресс',
            'description': 'Базовое упражнение для пресса.',
        },
    ]

    for data in photos:
        PhotoContent.objects.create(**data)
        print(f'✅ Создано: {data["title"]}')

    print(f'\n📸 Создано {PhotoContent.objects.count()} фото (без изображений)')
    print('⚠️ Загрузите изображения через админку: Content → Фото')
else:
    print(f'📸 Уже есть {PhotoContent.objects.count()} фото')