import os
from pathlib import Path

print("Удаление миграций...")

# Пути к папкам миграций
migrations_folders = [
    'users/migrations',
    'gym/migrations', 
    'content/migrations'
]

for folder in migrations_folders:
    folder_path = Path(folder)
    if folder_path.exists():
        for file in folder_path.iterdir():
            # Удаляем все кроме __init__.py
            if file.name != '__init__.py':
                try:
                    file.unlink()
                    print(f"  Удален: {file}")
                except Exception as e:
                    print(f"  Ошибка при удалении {file}: {e}")

print("Готово!")