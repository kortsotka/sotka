import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sotka_project.settings')
django.setup()

from users.models import CustomUser, Membership
from gym.models import GymInfo

# Информация о зале
if not GymInfo.objects.exists():
    GymInfo.objects.create(
        name='SOTKA',
        slogan='Дойди до предела своих возможностей',
        address='Республика Коми, с. Корткерос, ул. Набережная, дом 8',
        phone='8(82136)9-96-12, доб.1',
        email='info@sotka.ru',
        working_hours='Пн-Пт: 7:00 - 23:00\nСб-Вс: 8:00 - 22:00',
        description='Современный тренажерный зал SOTKA предлагает все необходимое для достижения ваших спортивных целей. Профессиональное оборудование, опытные тренеры и дружелюбная атмосфера помогут вам дойти до предела своих возможностей!',
        slogan_1='SOTKA: Дойди до предела своих возможностей',
        slogan_2='SOTKA — твой первый шаг к заветной сотне',
        slogan_3='Не будь тряпкой. Жми сотку',
        slogan_4='SOTKA: На сто процентов твой результат',
        slogan_5='SOTKA — где слабость превращается в силу. На все сто',
    )
    print('Информация о зале создана')

# Администратор
if not CustomUser.objects.filter(username='admin').exists():
    CustomUser.objects.create_superuser(
        username='admin', email='admin@sotka.ru', password='admin123',
        phone_number='+79000000000', user_type='admin',
        last_name='Админов', first_name='Админ', middle_name='Админович'
    )
    print('Администратор создан: admin / admin123')

# Сотрудники
staff = [
    ('reception1', 'reception123', 'reception1@sotka.ru', '+79000000001', 'reception', 'Петрова', 'Анна', 'Сергеевна'),
    ('trainer1', 'trainer123', 'trainer1@sotka.ru', '+79000000002', 'trainer', 'Сидоров', 'Иван', 'Петрович'),
]

for username, password, email, phone, utype, last, first, middle in staff:
    if not CustomUser.objects.filter(username=username).exists():
        CustomUser.objects.create_user(
            username=username, password=password, email=email,
            phone_number=phone, user_type=utype, is_staff=True,
            last_name=last, first_name=first, middle_name=middle
        )
        print(f'Сотрудник создан: {username} / {password}')

# Клиенты
clients = [
    ('client1', 'Клиентов', 'Сергей', 'Александрович', '+79000000101', 'adult'),
    ('student1', 'Студентов', 'Алексей', 'Игоревич', '+79000000102', 'student'),
    ('pensioner1', 'Пенсионеров', 'Николай', 'Васильевич', '+79000000103', 'pensioner'),
]

for username, last_name, first_name, middle_name, phone, category in clients:
    if not CustomUser.objects.filter(username=username).exists():
        CustomUser.objects.create_user(
            username=username, password='client123',
            email=f'{username}@example.com', phone_number=phone,
            user_type='client', client_category=category,
            last_name=last_name, first_name=first_name, middle_name=middle_name
        )
        print(f'Клиент создан: {username} / client123')

print('\nВсе начальные данные созданы!')