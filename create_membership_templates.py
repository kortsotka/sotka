import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sotka_project.settings')
django.setup()

from users.models import MembershipTemplate

# Удаляем старые шаблоны
MembershipTemplate.objects.all().delete()

templates = [
    {
        'name': 'Бесплатное посещение',
        'membership_type': 'free',
        'visits_count': 1,
        'duration_days': 60,
        'price_adult': 0,
        'price_student': 0,
        'price_schoolchild': 0,
        'price_pensioner': 0,
        'price_disabled': 0,
        'description': 'Бесплатное посещение (пробное, акция, льготное)',
    },
    {
        'name': 'Разовое посещение',
        'membership_type': 'single',
        'visits_count': 1,
        'duration_days': 60,
        'price_adult': 500,
        'price_student': 400,
        'price_schoolchild': 300,
        'price_pensioner': 350,
        'price_disabled': 250,
    },
    {
        'name': 'Абонемент на 3 посещения',
        'membership_type': '3_visits',
        'visits_count': 3,
        'duration_days': 60,
        'price_adult': 1350,
        'price_student': 1100,
        'price_schoolchild': 900,
        'price_pensioner': 950,
        'price_disabled': 700,
    },
    {
        'name': 'Абонемент на 6 посещений',
        'membership_type': '6_visits',
        'visits_count': 6,
        'duration_days': 60,
        'price_adult': 2400,
        'price_student': 2000,
        'price_schoolchild': 1600,
        'price_pensioner': 1700,
        'price_disabled': 1200,
    },
    {
        'name': 'Абонемент на 12 посещений',
        'membership_type': '12_visits',
        'visits_count': 12,
        'duration_days': 60,
        'price_adult': 4200,
        'price_student': 3500,
        'price_schoolchild': 2800,
        'price_pensioner': 3000,
        'price_disabled': 2100,
    },
    {
        'name': 'Абонемент на 24 посещения',
        'membership_type': '24_visits',
        'visits_count': 24,
        'duration_days': 60,
        'price_adult': 7200,
        'price_student': 6000,
        'price_schoolchild': 4800,
        'price_pensioner': 5000,
        'price_disabled': 3600,
    },
]

for data in templates:
    MembershipTemplate.objects.create(**data)
    print(f'Создан шаблон: {data["name"]}')

print(f'\nГотово! Создано {len(templates)} шаблонов абонементов.')
print('Включая бесплатное посещение!')