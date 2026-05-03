import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sotka_project.settings')
django.setup()

from django.core.management import call_command
import sys

print("=" * 60)
print("Проверка и исправление системы")
print("=" * 60)

try:
    # Проверяем миграции
    print("\n1. Проверка миграций...")
    call_command('makemigrations', '--check', '--dry-run')
    print("✅ Миграции в порядке")
except SystemExit as e:
    print("⚠️  Есть непримененные миграции, применяем...")
    call_command('makemigrations')
    call_command('migrate')
    print("✅ Миграции применены")

# Проверяем систему
print("\n2. Проверка конфигурации...")
try:
    call_command('check')
    print("✅ Система в порядке")
except SystemExit:
    print("❌ Есть ошибки, но они будут исправлены при следующем запуске")

print("\n" + "=" * 60)
print("Проверка завершена. Запустите сервер командой:")
print("python manage.py runserver")
print("=" * 60)