import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

print("Полный сброс базы данных и миграций...")

# Удаляем базу данных
db_path = BASE_DIR / 'db.sqlite3'
if db_path.exists():
    db_path.unlink()
    print("✅ База данных удалена")

# Удаляем все миграции
apps = ['users', 'gym', 'content']
for app in apps:
    migrations_dir = BASE_DIR / app / 'migrations'
    if migrations_dir.exists():
        # Удаляем все файлы миграций кроме __init__.py
        for file in migrations_dir.iterdir():
            if file.name != '__init__.py':
                file.unlink()
                print(f"✅ Удален: {file}")
        
        # Если __init__.py нет - создаем
        init_file = migrations_dir / '__init__.py'
        if not init_file.exists():
            init_file.touch()
            print(f"✅ Создан: {init_file}")

print("\nГотово! Теперь выполни:")
print("python manage.py makemigrations users")
print("python manage.py makemigrations gym")
print("python manage.py makemigrations content")
print("python manage.py migrate")
print("python create_initial_data.py")
print("python create_membership_templates.py")