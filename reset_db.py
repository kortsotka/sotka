import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sotka_project.settings')
django.setup()

import shutil
from pathlib import Path

print("Сброс базы данных и миграций...")

# Пути
BASE_DIR = Path(__file__).resolve().parent
db_path = BASE_DIR / 'db.sqlite3'
migrations_dirs = [
    BASE_DIR / 'users' / 'migrations',
    BASE_DIR / 'gym' / 'migrations',
    BASE_DIR / 'content' / 'migrations',
]

# Удаляем базу данных
if db_path.exists():
    db_path.unlink()
    print(f"✅ База данных удалена: {db_path}")

# Очищаем миграции (кроме __init__.py)
for migrations_dir in migrations_dirs:
    if migrations_dir.exists():
        for file in migrations_dir.iterdir():
            if file.name != '__init__.py':
                file.unlink()
                print(f"✅ Удален файл миграции: {file}")

print("\nГотово! Теперь выполните:")
print("python manage.py makemigrations users gym content")
print("python manage.py migrate")
print("python create_initial_data.py")