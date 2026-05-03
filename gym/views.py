from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.db.models import Q
from datetime import datetime, date, timedelta
import random
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from django.http import HttpResponse
from .models import GymVisit, GymInfo
from users.models import CustomUser, Membership, MembershipTemplate


def is_staff_user(user):
    if not user.is_authenticated:
        return False
    return user.user_type in ['reception', 'instructor', 'trainer', 'admin']


def generate_unique_username(last_name, first_name, middle_name=''):
    parts = []
    if last_name: parts.append(last_name.lower())
    if first_name: parts.append(first_name.lower())
    if middle_name: parts.append(middle_name.lower())
    base = '_'.join(parts) if parts else 'client'
    base = ''.join(c for c in base if c.isalnum() or c == '_')
    username = base
    counter = 1
    while CustomUser.objects.filter(username=username).exists():
        username = f"{base}_{counter}"
        counter += 1
    return username


def generate_unique_phone():
    while True:
        digits = ''.join([str(random.randint(0, 9)) for _ in range(10)])
        phone = f"+7{digits}"
        if not CustomUser.objects.filter(phone_number=phone).exists():
            return phone


def generate_unique_email(last_name, first_name, middle_name=''):
    parts = []
    if last_name: parts.append(last_name.lower())
    if first_name: parts.append(first_name.lower())
    if middle_name: parts.append(middle_name.lower()[0] if middle_name else '')
    base = '.'.join(parts) if parts else 'client'
    base = ''.join(c for c in base if c.isalnum() or c == '.')
    email = f"{base}@client.com"
    counter = 1
    while CustomUser.objects.filter(email=email).exists():
        email = f"{base}{counter}@client.com"
        counter += 1
    return email


def get_membership_templates():
    templates = MembershipTemplate.objects.filter(is_active=True).order_by('visits_count')
    result = []
    for t in templates:
        result.append({
            'type': t.membership_type,
            'name': t.get_membership_type_display(),
            'visits': t.visits_count,
            'duration_days': t.duration_days,
            'duration_months': t.duration_days // 30,
            'is_free': t.membership_type == 'free',
            'prices': {
                'adult': float(t.price_adult),
                'student': float(t.price_student),
                'schoolchild': float(t.price_schoolchild),
                'pensioner': float(t.price_pensioner),
                'disabled': float(t.price_disabled),
            }
        })
    return result


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def reception_dashboard(request):
    today = date.today()
    
    active_visits = GymVisit.objects.filter(exit_time__isnull=True).select_related('user').order_by('-entry_time')
    today_visits = GymVisit.objects.filter(entry_time__date=today).select_related('user').order_by('-entry_time')
    all_users = CustomUser.objects.filter(is_active=True).order_by('last_name', 'first_name', 'middle_name')
    active_memberships = Membership.objects.filter(is_active=True, remaining_visits__gt=0).select_related('user')
    membership_templates = get_membership_templates()
    
    stats = {
        'active_count': active_visits.count(),
        'total_today': today_visits.count(),
        'gym_count': active_visits.filter(visit_area='gym').count(),
        'fitness_count': active_visits.filter(visit_area='fitness').count(),
    }
    
    context = {
        'active_visits': active_visits,
        'today_visits': today_visits,
        'all_users': all_users,
        'active_memberships': active_memberships,
        'membership_templates': membership_templates,
        'membership_templates_json': json.dumps(membership_templates),
        'stats': stats,
        'today': today,
    }
    return render(request, 'gym/reception_dashboard.html', context)


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def mark_entry(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id', '').strip()
        visit_area = request.POST.get('visit_area', 'gym').strip()
        last_name = request.POST.get('last_name', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        middle_name = request.POST.get('middle_name', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()
        use_membership = request.POST.get('use_membership', 'yes')
        client_category = request.POST.get('client_category', '').strip()
        
        if not user_id:
            if last_name and first_name:
                try:
                    username = generate_unique_username(last_name, first_name, middle_name)
                    if not phone_number: phone_number = generate_unique_phone()
                    email = generate_unique_email(last_name, first_name, middle_name)
                    saved_category = client_category if client_category else 'adult'
                    
                    user = CustomUser.objects.create_user(
                        username=username, last_name=last_name, first_name=first_name,
                        middle_name=middle_name, phone_number=phone_number, email=email,
                        user_type='client', client_category=saved_category, password='client123'
                    )
                    messages.info(request, f'Создан клиент: {user.get_full_name()} ({user.get_client_category_display()})')
                except Exception as e:
                    messages.error(request, f'Ошибка: {str(e)}')
                    return redirect('/gym/reception/')
            else:
                messages.error(request, 'Введите фамилию и имя!')
                return redirect('/gym/reception/')
        else:
            try:
                user = CustomUser.objects.get(id=int(user_id))
                if last_name: user.last_name = last_name
                if first_name: user.first_name = first_name
                if middle_name: user.middle_name = middle_name
                if client_category:
                    user.client_category = client_category
                user.save()
            except (ValueError, CustomUser.DoesNotExist):
                messages.error(request, 'Клиент не найден!')
                return redirect('/gym/reception/')
        
        existing = GymVisit.objects.filter(user=user, exit_time__isnull=True).first()
        if existing:
            messages.warning(request, f'{user.get_full_name()} уже в зале!')
            return redirect('/gym/reception/')
        
        is_free_personnel = user.user_type in ['instructor', 'trainer', 'athlete', 'employee', 'admin']
        membership_used = None
        is_free_visit = False
        
        if not is_free_personnel and user.user_type == 'client':
            if use_membership == 'free':
                is_free_visit = True
            elif use_membership == 'yes':
                membership = Membership.objects.filter(
                    user=user, is_active=True, remaining_visits__gt=0,
                    expiration_date__gte=date.today()
                ).first()
                if not membership:
                    messages.error(request, 'Нет активного абонемента!')
                    return redirect('/gym/reception/')
                membership.remaining_visits -= 1
                membership_used = membership
                if membership.remaining_visits == 0: membership.is_active = False
                membership.save()
        
        visit = GymVisit.objects.create(
            user=user, entry_time=timezone.now(), visit_area=visit_area, marked_by=request.user
        )
        
        msg = f'✅ Вход: {user.get_full_name()} | {visit.get_visit_area_display()}'
        if membership_used: msg += f' | Ост: {membership_used.remaining_visits}/{membership_used.total_visits}'
        elif is_free_personnel: msg += ' | Бесплатно (персонал)'
        elif is_free_visit: msg += ' | Бесплатное посещение'
        else: msg += ' | Разовое посещение'
        
        messages.success(request, msg)
        return redirect('/gym/reception/')
    
    return redirect('/gym/reception/')


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def mark_exit(request, visit_id):
    visit = get_object_or_404(GymVisit, id=visit_id)
    if visit.exit_time:
        messages.warning(request, 'Выход уже отмечен')
    else:
        visit.exit_time = timezone.now()
        visit.exit_marked_by = request.user
        visit.save()
        messages.success(request, f'🚪 Выход: {visit.user.get_full_name()} | {visit.get_duration()}')
    return redirect('/gym/reception/')


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def sell_membership(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id', '').strip()
        membership_type = request.POST.get('membership_type', 'single').strip()
        price = request.POST.get('price', '0').strip()
        last_name = request.POST.get('last_name', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        middle_name = request.POST.get('middle_name', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()
        client_category = request.POST.get('client_category', '').strip()
        
        if user_id:
            try:
                user = CustomUser.objects.get(id=int(user_id))
            except (ValueError, CustomUser.DoesNotExist):
                messages.error(request, 'Клиент не найден')
                return redirect('/gym/reception/')
        elif last_name and first_name:
            try:
                username = generate_unique_username(last_name, first_name, middle_name)
                if not phone_number: phone_number = generate_unique_phone()
                email = generate_unique_email(last_name, first_name, middle_name)
                saved_category = client_category if client_category else 'adult'
                
                user = CustomUser.objects.create_user(
                    username=username, last_name=last_name, first_name=first_name,
                    middle_name=middle_name, phone_number=phone_number, email=email,
                    user_type='client', client_category=saved_category, password='client123'
                )
                messages.info(request, f'Создан клиент: {user.get_full_name()} ({user.get_client_category_display()})')
            except Exception as e:
                messages.error(request, f'Ошибка: {str(e)}')
                return redirect('/gym/reception/')
        else:
            messages.error(request, 'Введите фамилию и имя!')
            return redirect('/gym/reception/')
        
        if user_id and client_category:
            user.client_category = client_category
            user.save()
        
        template = MembershipTemplate.objects.filter(membership_type=membership_type, is_active=True).first()
        if template:
            visits_count = template.visits_count
            duration_days = template.duration_days
            if not price or float(price) == 0:
                price = str(template.get_price_for_category(user.client_category or 'adult'))
        else:
            visits_map = {'free': 1, 'single': 1, '3_visits': 3, '6_visits': 6, '12_visits': 12, '24_visits': 24}
            visits_count = visits_map.get(membership_type, 1)
            duration_days = 60
        
        existing = Membership.objects.filter(
            user=user, membership_type=membership_type, is_active=True,
            remaining_visits__gt=0, expiration_date__gte=date.today()
        ).first()
        
        if existing:
            existing.total_visits += visits_count
            existing.remaining_visits += visits_count
            existing.expiration_date = max(existing.expiration_date, date.today() + timedelta(days=duration_days))
            existing.price = float(existing.price or 0) + float(price or 0)
            existing.save()
            messages.success(request, f'💳 Суммировано! {user.get_full_name()}')
        else:
            Membership.objects.create(
                user=user, membership_type=membership_type, total_visits=visits_count,
                remaining_visits=visits_count, expiration_date=date.today() + timedelta(days=duration_days),
                sold_by=request.user, price=float(price) if price else 0
            )
            messages.success(request, f'💳 Продан абонемент: {user.get_full_name()}')
        
        return redirect('/gym/reception/')
    
    return redirect('/gym/reception/')


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def get_user_memberships(request, user_id):
    try:
        user = CustomUser.objects.get(id=user_id)
    except CustomUser.DoesNotExist:
        return JsonResponse({'error': 'Не найден'}, status=404)
    
    memberships = Membership.objects.filter(user=user, is_active=True, remaining_visits__gt=0)
    data = []
    for m in memberships:
        data.append({
            'id': m.id, 'type': m.get_membership_type_display(), 'type_code': m.membership_type,
            'total': m.total_visits, 'remaining': m.remaining_visits,
            'expiration': m.expiration_date.strftime('%d.%m.%Y'), 'price': str(m.price) if m.price else '0',
        })
    
    return JsonResponse({
        'user': user.get_full_name(),
        'category': user.client_category or '',
        'category_display': user.get_client_category_display() if user.client_category else 'Не указана',
        'has_category': bool(user.client_category),
        'memberships': data, 'has_membership': len(data) > 0,
    })


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def search_user(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2: return JsonResponse({'users': []})
    
    users = CustomUser.objects.filter(
        Q(username__icontains=query) | Q(first_name__icontains=query) |
        Q(last_name__icontains=query) | Q(middle_name__icontains=query) |
        Q(phone_number__icontains=query) | Q(email__icontains=query)
    ).filter(is_active=True)[:10]
    
    data = []
    for u in users:
        memberships = Membership.objects.filter(user=u, is_active=True, remaining_visits__gt=0, expiration_date__gte=date.today())
        data.append({
            'id': u.id, 'username': u.username, 'full_name': u.get_full_name(),
            'phone': u.phone_number, 'type': u.get_user_type_display(), 'type_code': u.user_type,
            'category': u.client_category or '', 'category_display': u.get_client_category_display() if u.client_category else 'Нет',
            'has_category': bool(u.client_category), 'has_membership': memberships.exists(),
            'in_gym': GymVisit.objects.filter(user=u, exit_time__isnull=True).exists(),
        })
    return JsonResponse({'users': data})


# ==================== ОТЧЕТЫ ====================

def create_excel_report(visits, title_period, filename):
    wb = Workbook()
    ws = wb.active
    ws.title = "Отчет посещений"
    
    orange_fill = PatternFill(start_color='FF6B00', end_color='FF6B00', fill_type='solid')
    light_gray_fill = PatternFill(start_color='F5F5F5', end_color='F5F5F5', fill_type='solid')
    white_fill = PatternFill(start_color='FFFFFF', end_color='FFFFFF', fill_type='solid')
    green_fill = PatternFill(start_color='E8F5E9', end_color='E8F5E9', fill_type='solid')
    light_orange_fill = PatternFill(start_color='FFF3E0', end_color='FFF3E0', fill_type='solid')
    
    title_font = Font(name='Calibri', size=18, bold=True, color='FF6B00')
    subtitle_font = Font(name='Calibri', size=10, color='666666')
    header_font = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
    data_font = Font(name='Calibri', size=10, color='333333')
    bold_font = Font(name='Calibri', size=12, bold=True, color='333333')
    
    center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
    right_align = Alignment(horizontal='right', vertical='center')
    
    thin_border = Border(
        left=Side(style='thin', color='DEE2E6'),
        right=Side(style='thin', color='DEE2E6'),
        top=Side(style='thin', color='DEE2E6'),
        bottom=Side(style='thin', color='DEE2E6')
    )
    
    # Заголовок
    ws.merge_cells('A1:L1')
    ws['A1'].value = f'ОТЧЕТ ПОСЕЩЕНИЙ {title_period}'
    ws['A1'].font = title_font
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws['A1'].fill = light_orange_fill
    ws.row_dimensions[1].height = 42
    
    ws.merge_cells('A2:L2')
    ws['A2'].value = 'SOTKA • Тренажерный зал • с. Корткерос, ул. Набережная, 8 • 8(82136)9-96-12'
    ws['A2'].font = subtitle_font
    ws['A2'].alignment = Alignment(horizontal='center', vertical='center')
    
    ws.merge_cells('A3:L3')
    ws['A3'].value = f'Сформирован: {timezone.now().strftime("%d.%m.%Y в %H:%M")}'
    ws['A3'].font = Font(name='Calibri', size=9, color='999999', italic=True)
    ws['A3'].alignment = Alignment(horizontal='right', vertical='center')
    
    # Заголовки таблицы
    headers = [
        ('№', 5), ('Фамилия', 16), ('Имя', 14), ('Отчество', 14),
        ('Телефон', 15), ('Тип клиента', 15), ('Категория', 14),
        ('Дата', 11), ('Вход', 9), ('Выход', 9),
        ('Время в зале', 13), ('Зона', 18),
    ]
    
    row = 5
    for col, (header, width) in enumerate(headers, 1):
        cell = ws.cell(row=row, column=col, value=header)
        cell.font = header_font
        cell.fill = orange_fill
        cell.alignment = center_align
        cell.border = thin_border
        ws.column_dimensions[get_column_letter(col)].width = width
    
    ws.row_dimensions[row].height = 30
    
    # Данные
    gym_count = 0
    fitness_count = 0
    active_count = 0
    total_count = visits.count()
    category_counts = {'adult': 0, 'student': 0, 'schoolchild': 0, 'pensioner': 0, 'disabled': 0, 'none': 0}
    
    for i, visit in enumerate(visits, 1):
        row = 5 + i
        ws.row_dimensions[row].height = 22
        
        is_active = not visit.exit_time
        if is_active: active_count += 1
        if visit.visit_area == 'gym': gym_count += 1
        else: fitness_count += 1
        
        cat = visit.user.client_category
        if cat: category_counts[cat] = category_counts.get(cat, 0) + 1
        else: category_counts['none'] += 1
        
        values = [
            i, visit.user.last_name or '—', visit.user.first_name or '—',
            visit.user.middle_name or '', visit.user.phone_number,
            visit.user.get_user_type_display(),
            visit.user.get_client_category_display() if visit.user.client_category else '—',
            visit.entry_time.strftime('%d.%m.%Y'),
            visit.entry_time.strftime('%H:%M'),
            visit.exit_time.strftime('%H:%M') if visit.exit_time else 'В ЗАЛЕ',
            visit.get_duration(), visit.get_visit_area_display(),
        ]
        
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.font = data_font
            cell.alignment = center_align if col in [1,5,6,7,8,9,10,11,12] else left_align
            cell.border = thin_border
            if is_active: cell.fill = green_fill
            elif i % 2 == 0: cell.fill = white_fill
            else: cell.fill = light_gray_fill
    
    # ИТОГО после таблицы
    summary_row = row + 2
    ws.merge_cells(f'A{summary_row}:D{summary_row}')
    ws.cell(row=summary_row, column=1, value='ВСЕГО:').font = Font(name='Calibri', size=14, bold=True, color='FF6B00')
    ws.cell(row=summary_row, column=1).alignment = right_align
    for c in range(1, 13): ws.cell(row=summary_row, column=c).fill = light_orange_fill; ws.cell(row=summary_row, column=c).border = thin_border
    
    ws.merge_cells(f'E{summary_row}:L{summary_row}')
    ws.cell(row=summary_row, column=5, value=f'Всего записей: {total_count}').font = bold_font
    ws.cell(row=summary_row, column=5).alignment = center_align
    ws.row_dimensions[summary_row].height = 30
    
    # Детализация
    detail_start = summary_row + 2
    
    details = [
        ('🏋️ Тренажерный зал', f'{gym_count} посещений'),
        ('🧘 Фитнес зал', f'{fitness_count} посещений'),
        ('🟢 Сейчас в зале', f'{active_count} человек'),
        ('✅ Завершено', f'{total_count - active_count} посещений'),
    ]
    
    for j, (label, value) in enumerate(details):
        r = detail_start + j
        ws.merge_cells(f'A{r}:F{r}')
        ws.cell(row=r, column=1, value=label).font = Font(name='Calibri', size=12, color='555555')
        ws.cell(row=r, column=1).alignment = right_align
        ws.merge_cells(f'G{r}:L{r}')
        ws.cell(row=r, column=7, value=value).font = Font(name='Calibri', size=14, bold=True, color='333333')
        ws.cell(row=r, column=7).alignment = center_align
        for c in range(1, 13): ws.cell(row=r, column=c).border = thin_border
        if j % 2 == 0: ws.cell(row=r, column=1).fill = white_fill
        else: ws.cell(row=r, column=1).fill = light_gray_fill
        ws.row_dimensions[r].height = 26
    
    # Категории
    cat_start = detail_start + len(details) + 2
    ws.merge_cells(f'A{cat_start}:L{cat_start}')
    ws.cell(row=cat_start, column=1, value='👥 РАСПРЕДЕЛЕНИЕ ПО КАТЕГОРИЯМ').font = Font(name='Calibri', size=13, bold=True, color='FF6B00')
    ws.cell(row=cat_start, column=1).alignment = center_align
    ws.cell(row=cat_start, column=1).fill = light_orange_fill
    ws.row_dimensions[cat_start].height = 28
    
    categories = [
        ('Взрослые', 'adult'), ('Студенты', 'student'), ('Школьники', 'schoolchild'),
        ('Пенсионеры', 'pensioner'), ('Инвалиды', 'disabled'), ('Без категории', 'none'),
    ]
    
    for j, (cat_name, cat_code) in enumerate(categories):
        r = cat_start + 1 + j
        count = category_counts.get(cat_code, 0)
        ws.merge_cells(f'A{r}:F{r}')
        ws.cell(row=r, column=1, value=cat_name).font = Font(name='Calibri', size=11, color='333333')
        ws.cell(row=r, column=1).alignment = right_align
        ws.merge_cells(f'G{r}:I{r}')
        ws.cell(row=r, column=7, value=count).font = Font(name='Calibri', size=16, bold=True, color='FF6B00')
        ws.cell(row=r, column=7).alignment = center_align
        ws.merge_cells(f'J{r}:L{r}')
        ws.cell(row=r, column=10, value='чел.').font = Font(name='Calibri', size=10, color='999999')
        for c in range(1, 13): ws.cell(row=r, column=c).border = thin_border
        ws.row_dimensions[r].height = 24
    
    # Подвал
    footer_row = cat_start + len(categories) + 3
    ws.merge_cells(f'A{footer_row}:L{footer_row}')
    ws.cell(row=footer_row, column=1, value=f'© SOTKA Gym | {timezone.now().strftime("%d.%m.%Y %H:%M")}')
    ws.cell(row=footer_row, column=1).font = Font(name='Calibri', size=8, color='BBBBBB', italic=True)
    ws.cell(row=footer_row, column=1).alignment = center_align
    
    ws.page_setup.orientation = 'landscape'
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def export_daily_report(request):
    today = date.today()
    visits = GymVisit.objects.filter(entry_time__date=today).select_related('user', 'marked_by').order_by('entry_time')
    return create_excel_report(visits, f'за {today.strftime("%d.%m.%Y")}', f'SOTKA_день_{today.strftime("%Y%m%d")}.xlsx')


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def export_week_report(request):
    today = date.today()
    week_ago = today - timedelta(days=7)
    visits = GymVisit.objects.filter(entry_time__date__gte=week_ago, entry_time__date__lte=today).select_related('user', 'marked_by').order_by('entry_time')
    return create_excel_report(visits, f'{week_ago.strftime("%d.%m.%Y")} - {today.strftime("%d.%m.%Y")}', f'SOTKA_неделя_{today.strftime("%Y%m%d")}.xlsx')


@login_required(login_url='/login/')
@user_passes_test(is_staff_user, login_url='/login/')
def export_month_report(request):
    today = date.today()
    month_ago = today - timedelta(days=30)
    visits = GymVisit.objects.filter(entry_time__date__gte=month_ago, entry_time__date__lte=today).select_related('user', 'marked_by').order_by('entry_time')
    return create_excel_report(visits, f'{month_ago.strftime("%d.%m.%Y")} - {today.strftime("%d.%m.%Y")}', f'SOTKA_месяц_{today.strftime("%Y%m%d")}.xlsx')