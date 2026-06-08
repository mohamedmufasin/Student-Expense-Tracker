from django.shortcuts import render, redirect
from .models import Expense
from django.db.models import Sum
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

@login_required(login_url='/login/')
def index(request):
    month = request.GET.get('month', '')
    expenses = Expense.objects.filter(user=request.user).order_by('-date')
    
    if month:
        year, mon = month.split('-')
        expenses = expenses.filter(date__year=year, date__month=mon)
    
    total = sum(e.amount for e in expenses)
    categories = ['Food', 'Transport', 'Books', 'Entertainment', 'Other']
    category_totals = []
    for cat in categories:
        qs = expenses.filter(category=cat)
        total_cat = qs.aggregate(Sum('amount'))['amount__sum'] or 0
        category_totals.append(float(total_cat))

    return render(request, 'expenses/index.html', {
        'expenses': expenses,
        'total': total,
        'category_totals': category_totals,
        'month': month,
    })

@login_required(login_url='/login/')
def add_expense(request):
    if request.method == 'POST':
        title = request.POST['title']
        amount = request.POST['amount']
        category = request.POST['category']
        Expense.objects.create(title=title, amount=amount, category=category, user=request.user)
        return redirect('index')
    return render(request, 'expenses/add.html')

@login_required(login_url='/login/')
def delete_expense(request, id):
    Expense.objects.get(id=id).delete()
    return redirect('index')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('index')
        else:
            return render(request, 'expenses/login.html', {'error': 'Invalid credentials!'})
    return render(request, 'expenses/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

import csv
from django.http import HttpResponse

@login_required(login_url='/login/')
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="expenses.csv"'
    writer = csv.writer(response)
    writer.writerow(['Title', 'Amount', 'Category', 'Date'])
    expenses = Expense.objects.filter(user=request.user)
    for e in expenses:
        writer.writerow([e.title, e.amount, e.category, e.date])
    return response
    
