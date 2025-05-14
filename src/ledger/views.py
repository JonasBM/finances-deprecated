from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import datetime, timedelta

from .models import (
    Account, 
    Category, 
    Transaction, 
    RecurringTransaction, 
    Budget, 
    Forecast
)
from .forms import (
    AccountForm,
    CategoryForm,
    TransactionForm,
    RecurringTransactionForm,
    BudgetForm
)


# Dashboard view
@login_required
def dashboard(request):
    """Main dashboard showing financial overview"""
    # Get accounts and their balances
    accounts = Account.objects.filter(user=request.user, is_active=True)
    total_balance = accounts.aggregate(total=Sum('balance'))['total'] or 0
    
    # Recent transactions
    recent_transactions = Transaction.objects.filter(
        account__user=request.user
    ).order_by('-date', '-created_at')[:10]
    
    # Get upcoming recurring transactions for the next 30 days
    today = timezone.now().date()
    thirty_days = today + timedelta(days=30)
    
    # Get monthly summary - income vs expenses
    start_of_month = today.replace(day=1)
    income = Transaction.objects.filter(
        account__user=request.user,
        transaction_type='INCOME',
        date__gte=start_of_month
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    expenses = Transaction.objects.filter(
        account__user=request.user,
        transaction_type='EXPENSE',
        date__gte=start_of_month
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Budget status
    budget_data = []
    budgets = Budget.objects.filter(
        user=request.user,
        period_start__lte=today,
        period_end__gte=today
    )
    
    for budget in budgets:
        spent = Transaction.objects.filter(
            account__user=request.user,
            category=budget.category,
            transaction_type='EXPENSE',
            date__gte=budget.period_start,
            date__lte=budget.period_end
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        budget_data.append({
            'category': budget.category.name,
            'budgeted': budget.amount,
            'spent': spent,
            'remaining': budget.amount - spent,
            'percent': int((spent / budget.amount) * 100) if budget.amount > 0 else 0
        })
    
    context = {
        'accounts': accounts,
        'total_balance': total_balance,
        'recent_transactions': recent_transactions,
        'income': income,
        'expenses': expenses,
        'net': income - expenses,
        'budget_data': budget_data,
    }
    
    return render(request, 'ledger/dashboard.html', context)


# Account views
@login_required
def account_list(request):
    """Display list of all user's accounts"""
    accounts = Account.objects.filter(user=request.user)
    
    context = {
        'accounts': accounts,
        'total_balance': accounts.aggregate(total=Sum('balance'))['total'] or 0
    }
    
    return render(request, 'ledger/account_list.html', context)


@login_required
def account_detail(request, pk):
    """Display account details and transactions"""
    account = get_object_or_404(Account, pk=pk, user=request.user)
    
    # Get transactions for this account
    transactions = Transaction.objects.filter(account=account).order_by('-date')
    
    # Transaction summary by category
    categories = Category.objects.filter(
        transactions__account=account
    ).distinct()
    
    category_summary = []
    for category in categories:
        total = Transaction.objects.filter(
            account=account, 
            category=category
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        category_summary.append({
            'category': category.name,
            'total': total
        })
    
    context = {
        'account': account,
        'transactions': transactions,
        'category_summary': category_summary
    }
    
    return render(request, 'ledger/account_detail.html', context)


@login_required
def account_create(request):
    """Create a new account"""
    if request.method == 'POST':
        form = AccountForm(request.POST)
        if form.is_valid():
            account = form.save(commit=False)
            account.user = request.user
            account.save()
            messages.success(request, 'Account created successfully.')
            return redirect('ledger:account_detail', pk=account.pk)
    else:
        form = AccountForm()
    
    return render(request, 'ledger/account_form.html', {'form': form})


@login_required
def account_edit(request, pk):
    """Edit an existing account"""
    account = get_object_or_404(Account, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = AccountForm(request.POST, instance=account)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account updated successfully.')
            return redirect('ledger:account_detail', pk=account.pk)
    else:
        form = AccountForm(instance=account)
    
    return render(request, 'ledger/account_form.html', {'form': form, 'account': account})


# Transaction views
@login_required
def transaction_list(request):
    """Display list of all transactions"""
    transactions = Transaction.objects.filter(
        account__user=request.user
    ).order_by('-date')
    
    context = {
        'transactions': transactions
    }
    
    return render(request, 'ledger/transaction_list.html', context)


@login_required
def transaction_detail(request, pk):
    """Display transaction details"""
    transaction = get_object_or_404(
        Transaction, 
        pk=pk, 
        account__user=request.user
    )
    
    return render(request, 'ledger/transaction_detail.html', {'transaction': transaction})


@login_required
def transaction_create(request):
    """Create a new transaction"""
    if request.method == 'POST':
        form = TransactionForm(request.POST, user=request.user)
        if form.is_valid():
            transaction = form.save()
            messages.success(request, 'Transaction created successfully.')
            return redirect('ledger:transaction_detail', pk=transaction.pk)
    else:
        form = TransactionForm(user=request.user)
    
    return render(request, 'ledger/transaction_form.html', {'form': form})


@login_required
def transaction_edit(request, pk):
    """Edit an existing transaction"""
    transaction = get_object_or_404(
        Transaction, 
        pk=pk, 
        account__user=request.user
    )
    
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated successfully.')
            return redirect('ledger:transaction_detail', pk=transaction.pk)
    else:
        form = TransactionForm(instance=transaction, user=request.user)
    
    return render(request, 'ledger/transaction_form.html', {'form': form, 'transaction': transaction})


# Category views
@login_required
def category_list(request):
    """Display list of all categories"""
    categories = Category.objects.filter(user=request.user)
    
    return render(request, 'ledger/category_list.html', {'categories': categories})


@login_required
def category_create(request):
    """Create a new category"""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Category created successfully.')
            return redirect('ledger:category_list')
    else:
        form = CategoryForm()
    
    return render(request, 'ledger/category_form.html', {'form': form})


@login_required
def category_edit(request, pk):
    """Edit an existing category"""
    category = get_object_or_404(Category, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully.')
            return redirect('ledger:category_list')
    else:
        form = CategoryForm(instance=category)
    
    return render(request, 'ledger/category_form.html', {'form': form, 'category': category})


# Recurring Transaction views
@login_required
def recurring_list(request):
    """Display list of all recurring transactions"""
    recurring = RecurringTransaction.objects.filter(
        account__user=request.user
    )
    
    return render(request, 'ledger/recurring_list.html', {'recurring': recurring})


@login_required
def recurring_detail(request, pk):
    """Display recurring transaction details"""
    recurring = get_object_or_404(
        RecurringTransaction, 
        pk=pk, 
        account__user=request.user
    )
    
    return render(request, 'ledger/recurring_detail.html', {'recurring': recurring})


@login_required
def recurring_create(request):
    """Create a new recurring transaction"""
    if request.method == 'POST':
        form = RecurringTransactionForm(request.POST, user=request.user)
        if form.is_valid():
            recurring = form.save()
            messages.success(request, 'Recurring transaction created successfully.')
            return redirect('ledger:recurring_detail', pk=recurring.pk)
    else:
        form = RecurringTransactionForm(user=request.user)
    
    return render(request, 'ledger/recurring_form.html', {'form': form})


@login_required
def recurring_edit(request, pk):
    """Edit an existing recurring transaction"""
    recurring = get_object_or_404(
        RecurringTransaction, 
        pk=pk, 
        account__user=request.user
    )
    
    if request.method == 'POST':
        form = RecurringTransactionForm(request.POST, instance=recurring, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Recurring transaction updated successfully.')
            return redirect('ledger:recurring_detail', pk=recurring.pk)
    else:
        form = RecurringTransactionForm(instance=recurring, user=request.user)
    
    return render(request, 'ledger/recurring_form.html', {'form': form, 'recurring': recurring})


# Budget views
@login_required
def budget_list(request):
    """Display list of all budgets"""
    budgets = Budget.objects.filter(user=request.user)
    
    return render(request, 'ledger/budget_list.html', {'budgets': budgets})


@login_required
def budget_create(request):
    """Create a new budget"""
    if request.method == 'POST':
        form = BudgetForm(request.POST, user=request.user)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.save()
            messages.success(request, 'Budget created successfully.')
            return redirect('ledger:budget_list')
    else:
        form = BudgetForm(user=request.user)
    
    return render(request, 'ledger/budget_form.html', {'form': form})


@login_required
def budget_edit(request, pk):
    """Edit an existing budget"""
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = BudgetForm(request.POST, instance=budget, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Budget updated successfully.')
            return redirect('ledger:budget_list')
    else:
        form = BudgetForm(instance=budget, user=request.user)
    
    return render(request, 'ledger/budget_form.html', {'form': form, 'budget': budget})


# Forecast views
@login_required
def forecast_list(request):
    """Display list of all forecasts"""
    forecasts = Forecast.objects.filter(user=request.user)
    
    return render(request, 'ledger/forecast_list.html', {'forecasts': forecasts})


# Report views
@login_required
def monthly_report(request):
    """Display monthly income and expense report"""
    year = int(request.GET.get('year', timezone.now().year))
    month = int(request.GET.get('month', timezone.now().month))
    
    # Create date for selected month
    selected_date = datetime(year, month, 1).date()
    next_month = selected_date.replace(day=28) + timedelta(days=4)
    next_month = next_month.replace(day=1)
    
    # Get transactions for this month
    transactions = Transaction.objects.filter(
        account__user=request.user,
        date__gte=selected_date,
        date__lt=next_month
    )
    
    # Calculate total income and expenses
    income = transactions.filter(
        transaction_type='INCOME'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    expenses = transactions.filter(
        transaction_type='EXPENSE'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Get transactions by category
    categories = Category.objects.filter(
        transactions__in=transactions
    ).distinct()
    
    category_data = []
    for category in categories:
        cat_transactions = transactions.filter(category=category)
        total = cat_transactions.aggregate(total=Sum('amount'))['total'] or 0
        
        category_data.append({
            'category': category.name,
            'total': total,
            'transactions': cat_transactions
        })
    
    context = {
        'selected_date': selected_date,
        'income': income,
        'expenses': expenses,
        'net': income - expenses,
        'category_data': category_data,
    }
    
    return render(request, 'ledger/monthly_report.html', context)


@login_required
def annual_report(request):
    """Display annual income and expense report"""
    year = int(request.GET.get('year', timezone.now().year))
    
    # Get transactions for this year
    start_date = datetime(year, 1, 1).date()
    end_date = datetime(year, 12, 31).date()
    
    transactions = Transaction.objects.filter(
        account__user=request.user,
        date__gte=start_date,
        date__lte=end_date
    )
    
    # Calculate total income and expenses
    income = transactions.filter(
        transaction_type='INCOME'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    expenses = transactions.filter(
        transaction_type='EXPENSE'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Get monthly breakdown
    monthly_data = []
    for month in range(1, 13):
        month_start = datetime(year, month, 1).date()
        if month == 12:
            month_end = datetime(year, month, 31).date()
        else:
            month_end = datetime(year, month + 1, 1).date() - timedelta(days=1)
        
        month_transactions = transactions.filter(
            date__gte=month_start, 
            date__lte=month_end
        )
        
        month_income = month_transactions.filter(
            transaction_type='INCOME'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        month_expenses = month_transactions.filter(
            transaction_type='EXPENSE'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        monthly_data.append({
            'month': month_start.strftime('%B'),
            'income': month_income,
            'expenses': month_expenses,
            'net': month_income - month_expenses
        })
    
    context = {
        'year': year,
        'income': income,
        'expenses': expenses,
        'net': income - expenses,
        'monthly_data': monthly_data,
    }
    
    return render(request, 'ledger/annual_report.html', context)


@login_required
def category_report(request):
    """Display spending by category report"""
    # Default to current month if not specified
    year = int(request.GET.get('year', timezone.now().year))
    month = int(request.GET.get('month', timezone.now().month))
    
    # Create date for selected month
    selected_date = datetime(year, month, 1).date()
    next_month = selected_date.replace(day=28) + timedelta(days=4)
    next_month = next_month.replace(day=1)
    
    # Get transactions for this month
    transactions = Transaction.objects.filter(
        account__user=request.user,
        date__gte=selected_date,
        date__lt=next_month,
        transaction_type='EXPENSE'
    )
    
    # Get spending by category
    categories = Category.objects.filter(
        transactions__in=transactions
    ).distinct()
    
    category_data = []
    for category in categories:
        total = transactions.filter(
            category=category
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        category_data.append({
            'category': category.name,
            'total': total
        })
    
    # Calculate total expenses
    total_expenses = transactions.aggregate(total=Sum('amount'))['total'] or 0
    
    context = {
        'selected_date': selected_date,
        'category_data': sorted(category_data, key=lambda x: x['total'], reverse=True),
        'total_expenses': total_expenses,
    }
    
    return render(request, 'ledger/category_report.html', context)
