from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
import re
from .models import User, Statement, Review
from datetime import date

class UserRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'fio', 'phone', 'email', 'password1', 'password2']
        labels = {
            'fio': 'Введите ФИО:',
            'phone': 'Введите номер телефона:',
            'email': 'Введите почту:',
        }
    
    def clean_username(self):
        username = self.cleaned_data['username']
        if len(username) < 6:
            raise ValidationError("Логин должен содержать минимум 6 символов")
        return username
    
    def clean_fio(self):
        fio = self.cleaned_data['fio']
        if not re.match(r'^[а-яА-ЯёЁ\s]+$', fio):
            raise ValidationError("ФИО должно содержать только русские буквы")
        return fio
    
    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if phone and not re.match(r'^\d{11}$', phone):
            raise ValidationError("Телефон должен содержать 11 цифр")
        return phone

class UserLoginForm(AuthenticationForm):
    class Meta:
        model = User
        fields = ['username', 'password']

class CreateStatement(forms.ModelForm):
    class Meta:
        model = Statement
        fields = ['product', 'payment_method', 'desired_start_date']
        labels = {
            'product': 'Выберите продукт',
            'payment_method': 'Способ оплаты',
            'desired_start_date': 'Желаемая дата начала производства',
        }
        widgets = {
            'desired_start_date': forms.DateInput(attrs={'type': 'date'}),
            'product': forms.Select(attrs={'class': 'form-select'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def clean_desired_start_date(self):
        desired_date = self.cleaned_data['desired_start_date']
        if desired_date < date.today():
            raise ValidationError("Дата начала производства не может быть в прошлом")
        return desired_date


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        labels = {
            'rating': 'Оценка курса',
            'comment': 'Ваш отзыв',
        }
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Поделитесь вашими впечатлениями о курсе...'}),
            'rating': forms.RadioSelect(attrs={'class': 'rating-radio'}),
        }