from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    fio = models.CharField(max_length=100, verbose_name='ФИО')
    phone = models.CharField(max_length=11, unique=True, null=True, verbose_name='Телефон')
    email = models.EmailField(unique=True, verbose_name='Email')

    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_user_set',
        related_query_name='user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_set',
        related_query_name='user',
    )

    def __str__(self):
        return self.username


class Statement(models.Model):
    PRODUCT_CHOICES = [
        ('seeds', 'Очистка обуви'),
        ('powder', 'Реставрация обуви'),
        ('oil', 'Покраска обуви'),
        ('prepared', 'Пошив обуви'),
    ]

    PAYMENT_CHOICES = [
        ('cash', 'Наличные'),
        ('card', 'Банковская карта'),
        ('invoice', 'Безналичный расчет (счет)'),
    ]

    STATUS_CHOICES = [
        ('pending', 'На рассмотрении'),
        ('processing', 'В работе'),
        ('completed', 'Завершено'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Клиент')
    unique_id = models.IntegerField(unique=True, verbose_name='Номер заявки')

    product = models.CharField(
        max_length=20, 
        choices=PRODUCT_CHOICES, 
        verbose_name='Работа',
        default='seeds'
    )

    payment_method = models.CharField(
        max_length=15,
        choices=PAYMENT_CHOICES,
        verbose_name='Способ оплаты',
        default='cash'
    )

    desired_start_date = models.DateField(
        verbose_name='Желаемая дата начала работы над заказом',
        default=timezone.now
    )

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Статус'
    )

    date_request = models.DateField(
        default=timezone.now,
        verbose_name='Дата подачи заявки'
    )

    quantity_kg = models.PositiveIntegerField(
        verbose_name='Количество (кг)', 
        default=1
    )

    def __str__(self):
        return f"Заказ {self.unique_id} - {self.user.username}"


class Review(models.Model):
    RATING_CHOICES = [
        (5, '⭐⭐⭐⭐⭐'),
        (4, '⭐⭐⭐⭐'),
        (3, '⭐⭐⭐'),
        (2, '⭐⭐'),
        (1, '⭐'),
    ]

    statement = models.OneToOneField(
        Statement,
        on_delete=models.CASCADE,
        verbose_name='Заказ'
    )

    rating = models.IntegerField(choices=RATING_CHOICES, verbose_name='Оценка качества выполненной работы')
    comment = models.TextField(max_length=1000, verbose_name='Комментарий клиента')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отзыва')

    def __str__(self):
        return f"Отзыв на заказ #{self.statement.unique_id}"

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
