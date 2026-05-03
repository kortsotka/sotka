from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import CustomUser, Membership, MembershipTemplate


class MembershipInline(admin.TabularInline):
    model = Membership
    fk_name = 'user'
    extra = 0
    fields = ('membership_type', 'total_visits', 'remaining_visits', 'purchase_date', 'expiration_date', 'is_active', 'price')
    readonly_fields = ('purchase_date',)
    can_delete = False


class CustomUserAdmin(UserAdmin):
    model = CustomUser
    
    list_display = ['username', 'get_full_name', 'email', 'phone_number', 'user_type', 'client_category', 'is_active', 'get_avatar_preview']
    list_filter = ['user_type', 'client_category', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'phone_number', 'first_name', 'last_name', 'middle_name']
    
    # Группировка полей в форме редактирования
    fieldsets = (
        ('Учетные данные', {
            'fields': ('username', 'password')
        }),
        ('Личная информация', {
            'fields': ('last_name', 'first_name', 'middle_name', 'email', 'phone_number', 'birth_date', 'avatar', 'notes'),
            'classes': ('wide',)
        }),
        ('Тип пользователя и категория', {
            'fields': ('user_type', 'client_category'),
            'classes': ('wide',)
        }),
        ('Права доступа', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Важные даты', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )
    
    # Поля при создании нового пользователя
    add_fieldsets = (
        ('Основная информация', {
            'classes': ('wide',),
            'fields': ('username', 'email', 'phone_number', 'password1', 'password2'),
        }),
        ('ФИО', {
            'classes': ('wide',),
            'fields': ('last_name', 'first_name', 'middle_name'),
        }),
        ('Тип и категория', {
            'classes': ('wide',),
            'fields': ('user_type', 'client_category'),
        }),
        ('Права', {
            'classes': ('wide',),
            'fields': ('is_active', 'is_staff', 'is_superuser'),
        }),
    )
    
    inlines = [MembershipInline]
    readonly_fields = ['last_login', 'date_joined']
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'ФИО'
    get_full_name.admin_order_field = 'last_name'
    
    def get_avatar_preview(self, obj):
        if obj.avatar:
            return format_html('<img src="{}" style="width: 40px; height: 40px; border-radius: 50%; object-fit: cover;" />', obj.avatar.url)
        return ''
    get_avatar_preview.short_description = 'Аватар'


@admin.register(MembershipTemplate)
class MembershipTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'membership_type', 'visits_count', 'duration_days', 
                   'price_adult', 'price_student', 'price_schoolchild', 'price_pensioner', 'price_disabled', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name']
    list_editable = ['price_adult', 'price_student', 'price_schoolchild', 'price_pensioner', 'price_disabled', 'duration_days', 'is_active']
    
    fieldsets = (
        ('Основное', {
            'fields': ('name', 'membership_type', 'visits_count', 'duration_days', 'is_active', 'description')
        }),
        ('Цены по категориям', {
            'fields': ('price_adult', 'price_student', 'price_schoolchild', 'price_pensioner', 'price_disabled'),
            'description': 'Установите цены для каждой категории клиентов'
        }),
    )


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'membership_type', 'total_visits', 'remaining_visits', 
                   'purchase_date', 'expiration_date', 'is_active', 'price']
    list_filter = ['membership_type', 'is_active', 'purchase_date']
    search_fields = ['user__username', 'user__last_name', 'user__first_name', 'user__phone_number']


admin.site.register(CustomUser, CustomUserAdmin)