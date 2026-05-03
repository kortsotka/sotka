from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    last_name = forms.CharField(max_length=150, required=True, label='Фамилия')
    first_name = forms.CharField(max_length=150, required=True, label='Имя')
    middle_name = forms.CharField(max_length=150, required=False, label='Отчество')
    phone_number = forms.CharField(max_length=15, required=True, label='Номер телефона')
    email = forms.EmailField(required=True, label='Email')
    
    class Meta:
        model = CustomUser
        fields = ('username', 'last_name', 'first_name', 'middle_name', 'email', 'phone_number', 'password1', 'password2')
    
    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        phone = ''.join(c for c in phone if c.isdigit() or c == '+')
        if not phone.startswith('+'):
            if phone.startswith('8'): phone = '+7' + phone[1:]
            elif phone.startswith('7'): phone = '+' + phone
            else: phone = '+7' + phone
        if CustomUser.objects.filter(phone_number=phone).exists():
            raise forms.ValidationError('Этот номер телефона уже зарегистрирован!')
        if len(phone) < 11:
            raise forms.ValidationError('Введите корректный номер телефона!')
        return phone
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('Этот email уже зарегистрирован!')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.last_name = self.cleaned_data['last_name']
        user.first_name = self.cleaned_data['first_name']
        user.middle_name = self.cleaned_data.get('middle_name', '')
        user.phone_number = self.cleaned_data['phone_number']
        user.email = self.cleaned_data['email']
        user.user_type = 'client'
        # Категория по умолчанию при регистрации
        user.client_category = 'adult'
        if commit:
            user.save()
        return user