from django.shortcuts import render, redirect
from django.contrib import messages, auth
from .models import Statement, Review
from .forms import *
import random
from django.contrib.auth import logout

def index(request):
    if request.user.is_superuser:
        return redirect("admin_panel")  
    if request.user.is_authenticated:
        statements = Statement.objects.filter(user=request.user)
        return render(request, "index.html", {"user": request.user, "statements": statements})
    else:
        return render(request, "index.html")

def register(request):
    if request.user.is_authenticated:
        return redirect("index")
    
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Вы успешно зарегистрированы! Теперь войдите в систему.")
            return redirect("login")
        else:
            for _, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = UserRegistrationForm()
        
    return render(request, "register.html", {"form": form})


def login(request):
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            username = request.POST['username']
            password = request.POST['password']
            user = auth.authenticate(username=username, password=password)
            if user:
                auth.login(request, user)
                return redirect('index')
    else:
        form = UserLoginForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('index')

def reviews_list(request):
    reviews = Review.objects.all().order_by('-created_at')
    return render(request, 'reviews_list.html', {'reviews': reviews})

def make_statement(request):
    if request.user.is_superuser:
        return redirect('admin_panel')
    
    if request.user.is_authenticated:
        if request.method == 'POST':
            form = CreateStatement(request.POST)
            if form.is_valid():
                stat = form.save(commit=False)
                stat.user = request.user
                # dangerous
                stat.unique_id = random.randint(1488, 9999)
                stat.save()
                return redirect('index')
        else:
            form = CreateStatement()
            return render(request, 'make_stat.html', {'user': request.user, 'form': form})
    else:
        return redirect('index')


def admin_panel(request):
    if request.user.is_superuser:
        statements = Statement.objects.all().order_by('-date_request')
        return render(request, 'admin_panel.html', {'statements': statements, 'variants': Statement.STATUS_CHOICES})
    else:
        return redirect('index')




def update_status(request, statement_id):
    if request.user.is_superuser and request.method == 'POST':
        statement = Statement.objects.get(id=statement_id)
        new_status = request.POST.get('status')
        print("NEW STATUS", new_status)
        
        print("[t(Statement.STATUS_CHOICES)]", dict(Statement.STATUS_CHOICES))

        if new_status in dict(Statement.STATUS_CHOICES):
            statement.status = new_status
            statement.save()
            messages.success(request, f'Статус заказа #{statement.unique_id} изменен')
        return redirect('admin_panel')
    return redirect('index')

def deny(request):
    if request.method == 'POST':
        statement_id = request.POST.get('id')
        statement = Statement.objects.get(id=statement_id)
        statement.status = 'Отклонено'  
        statement.save()
        return redirect('admin_panel')  
    return redirect('admin_panel') 

def accept(request):
    if request.method == 'POST':
        statement_id = request.POST.get('id')
        statement = Statement.objects.get(id=statement_id)
        statement.status = 'Принято'
        statement.save()
        return redirect('admin_panel')
    return redirect('admin_panel')


def leave_review(request, statement_id):
    if request.user.is_authenticated:
        try:
            statement = Statement.objects.get(id=statement_id, user=request.user, status='completed')
            
            # Проверяем, не оставлен ли уже отзыв
            if hasattr(statement, 'review'):
                messages.warning(request, 'Вы уже оставили отзыв на эту услугу')
                return redirect('index')
            
            if request.method == 'POST':
                form = ReviewForm(request.POST)
                if form.is_valid():
                    review = form.save(commit=False)
                    review.statement = statement
                    review.save()
                    messages.success(request, 'Спасибо за ваш отзыв!')
                    return redirect('index')
            else:
                form = ReviewForm()
            
            return render(request, 'leave_review.html', {
                'form': form, 
                'statement': statement,
                'user': request.user
            })
            
        except Statement.DoesNotExist:
            messages.error(request, 'Заказ не найдена или производство еще не завершено')
            return redirect('index')
    else:
        return redirect('login')
