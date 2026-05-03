from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from users.admin_views import dashboard_view, export_full_report

urlpatterns = [
    path('admin/dashboard/', dashboard_view, name='admin-dashboard'),
    path('admin/export-full-report/', export_full_report, name='admin-export-full'),
    path('admin/', admin.site.urls),
    path('', include('users.urls')),
    path('gym/', include('gym.urls')),
    path('content/', include('content.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)