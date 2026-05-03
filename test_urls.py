import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sotka_project.settings')
django.setup()

from django.urls import get_resolver, URLPattern, URLResolver

def show_urls(urllist, depth=0):
    for entry in urllist:
        if isinstance(entry, URLPattern):
            print('  ' * depth + f"├─ {entry.pattern} → {entry.name}")
        elif isinstance(entry, URLResolver):
            print('  ' * depth + f"└─ {entry.pattern}")
            show_urls(entry.url_patterns, depth + 1)

print("=" * 60)
print("Список всех URL в проекте:")
print("=" * 60)
show_urls(get_resolver().url_patterns)