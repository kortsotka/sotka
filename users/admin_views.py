from django.shortcuts import render, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Count, Sum
from django.utils import timezone
from datetime import datetime, timedelta
from .models import CustomUser, Membership
from gym.models import GymVisit
import openpyxl
from django.http import HttpResponse

@staff_member_required
def dashboard_view(request):
    """Главная панель управления"""
    # Основная статистика
    today = timezone.now().date()
    
    stats = {
        'total_users': CustomUser.objects.count(),
        'active_users': CustomUser.objects.filter(is_active=True).count(),
        'new_users_today': CustomUser.objects.filter(date_joined__date=today).count(),
        'total_memberships': Membership.objects.filter(is_active=True).count(),
        'memberships_sold_today': Membership.objects.filter(purchase_date__date=today).count(),
        'active_visits': GymVisit.objects.filter(exit_time__isnull=True).count(),
        'total_visits_today': GymVisit.objects.filter(entry_time__date=today).count(),
    }
    
    # Последние регистрации
    recent_users = CustomUser.objects.order_by('-date_joined')[:10]
    
    # Последние проданные абонементы
    recent_memberships = Membership.objects.select_related('user', 'sold_by').order_by('-purchase_date')[:10]
    
    # Активные посещения сейчас
    active_visits = GymVisit.objects.filter(exit_time__isnull=True).select_related('user', 'marked_by')
    
    # Статистика по дням за последнюю неделю
    week_ago = today - timedelta(days=7)
    daily_stats = []
    for i in range(7):
        day = week_ago + timedelta(days=i)
        visits = GymVisit.objects.filter(entry_time__date=day).count()
        new_users = CustomUser.objects.filter(date_joined__date=day).count()
        daily_stats.append({
            'date': day,
            'visits': visits,
            'new_users': new_users,
        })
    
    context = {
        'title': 'Панель управления SOTKA',
        'stats': stats,
        'recent_users': recent_users,
        'recent_memberships': recent_memberships,
        'active_visits': active_visits,
        'daily_stats': daily_stats,
    }
    
    return render(request, 'admin/dashboard.html', context)

@staff_member_required
def export_full_report(request):
    """Полный экспорт данных"""
    wb = openpyxl.Workbook()
    
    # Лист 1: Пользователи
    ws_users = wb.active
    ws_users.title = "Пользователи"
    headers_users = ['ID', 'Имя', 'Email', 'Телефон', 'Тип', 'Категория', 'Дата регистрации', 'Активен']
    ws_users.append(headers_users)
    
    for user in CustomUser.objects.all():
        ws_users.append([
            user.id, user.get_full_name(), user.email, user.phone_number,
            user.get_user_type_display(),
            user.get_client_category_display() if user.client_category else '-',
            user.date_joined.strftime('%d.%m.%Y'), 'Да' if user.is_active else 'Нет'
        ])
    
    # Лист 2: Абонементы
    ws_memberships = wb.create_sheet("Абонементы")
    headers_memb = ['ID', 'Клиент', 'Тип', 'Всего', 'Осталось', 'Дата покупки', 'Срок', 'Активен', 'Цена']
    ws_memberships.append(headers_memb)
    
    for memb in Membership.objects.select_related('user'):
        ws_memberships.append([
            memb.id, memb.user.get_full_name(), memb.get_membership_type_display(),
            memb.total_visits, memb.remaining_visits,
            memb.purchase_date.strftime('%d.%m.%Y'), memb.expiration_date.strftime('%d.%m.%Y'),
            'Да' if memb.is_active else 'Нет', float(memb.price) if memb.price else 0
        ])
    
    # Лист 3: Посещения
    ws_visits = wb.create_sheet("Посещения")
    headers_visits = ['ID', 'Клиент', 'Тип', 'Категория', 'Дата', 'Вход', 'Выход', 'Зона']
    ws_visits.append(headers_visits)
    
    for visit in GymVisit.objects.select_related('user'):
        ws_visits.append([
            visit.id, visit.user.get_full_name(),
            visit.user.get_user_type_display(),
            visit.user.get_client_category_display() if visit.user.client_category else '-',
            visit.entry_time.strftime('%d.%m.%Y'),
            visit.entry_time.strftime('%H:%M'),
            visit.exit_time.strftime('%H:%M') if visit.exit_time else '-',
            visit.get_visit_area_display()
        ])
    
    # Автоширина для всех листов
    for ws in [ws_users, ws_memberships, ws_visits]:
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="full_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    wb.save(response)
    return response