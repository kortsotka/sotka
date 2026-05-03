from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
import os
from .forms import CustomUserCreationForm
from .models import CustomUser, Membership
from gym.models import GymVisit


def home(request):
    from gym.models import GymInfo
    gym_info = GymInfo.objects.first()
    return render(request, 'home.html', {'gym_info': gym_info})


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.user_type = 'client'
            user.save()
            
            # Указываем бэкенд явно при входе
            login(request, user, backend='users.backends.PhoneOrUsernameBackend')
            messages.success(request, f'🎉 Добро пожаловать в SOTKA, {user.first_name}! Ваш аккаунт успешно создан!')
            return redirect('/profile/')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile(request):
    user = request.user
    memberships = Membership.objects.filter(user=user, is_active=True)
    visits = GymVisit.objects.filter(user=user).order_by('-entry_time')[:20]
    
    total_visits = GymVisit.objects.filter(user=user).count()
    this_month = GymVisit.objects.filter(
        user=user,
        entry_time__month=timezone.now().month,
        entry_time__year=timezone.now().year
    ).count()
    
    context = {
        'user': user,
        'memberships': memberships,
        'visits': visits,
        'total_visits': total_visits,
        'this_month': this_month,
    }
    return render(request, 'profile.html', context)


@login_required
def upload_avatar(request):
    """Загрузка аватарки"""
    if request.method == 'POST' and request.FILES.get('avatar'):
        avatar = request.FILES['avatar']
        
        if avatar.size > 5 * 1024 * 1024:
            messages.error(request, 'Файл слишком большой! Максимальный размер 5 МБ.')
            return redirect('/profile/')
        
        allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/webp']
        if avatar.content_type not in allowed_types:
            messages.error(request, 'Неподдерживаемый формат! Используйте JPEG, PNG или WebP.')
            return redirect('/profile/')
        
        if request.user.avatar:
            old_path = os.path.join(settings.MEDIA_ROOT, str(request.user.avatar))
            if os.path.exists(old_path):
                os.remove(old_path)
        
        request.user.avatar = avatar
        request.user.save()
        messages.success(request, '📷 Аватар обновлен!')
        return redirect('/profile/')
    
    return redirect('/profile/')