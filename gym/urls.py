from django.urls import path
from . import views

urlpatterns = [
    path('reception/', views.reception_dashboard, name='reception_dashboard'),
    path('mark-entry/', views.mark_entry, name='mark_entry'),
    path('mark-exit/<int:visit_id>/', views.mark_exit, name='mark_exit'),
    path('sell-membership/', views.sell_membership, name='sell_membership'),
    path('search-user/', views.search_user, name='search_user'),
    path('get-user-memberships/<int:user_id>/', views.get_user_memberships, name='get_user_memberships'),
    path('export-report/', views.export_daily_report, name='export_daily_report'),
    path('export-week/', views.export_week_report, name='export_week_report'),
    path('export-month/', views.export_month_report, name='export_month_report'),
]