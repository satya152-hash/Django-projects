
from datetime import date, datetime
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count
from django.contrib import messages
from django.utils import timezone

from .models import Expense
from .forms import ExpenseForm


def home(request):

    today = timezone.localdate()

    # Selected month
    month_value = request.POST.get(
        'month',
        request.GET.get('month', today.strftime('%Y-%m'))
    )

    try:
        selected_month = datetime.strptime(
            month_value, '%Y-%m'
        ).date()
    except ValueError:
        selected_month = today.replace(day=1)

    # Add expense
    if request.method == 'POST':

        if request.POST.get('action') == 'delete':

            expense = get_object_or_404(
                Expense,
                id=request.POST.get('expense_id')
            )

            expense.delete()

            messages.success(request, 'Expense deleted.')

            return redirect(
                f"/?month={selected_month.strftime('%Y-%m')}"
            )

        form = ExpenseForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(request, 'Expense added successfully!')

            return redirect(
                f"/?month={selected_month.strftime('%Y-%m')}"
            )

    else:
        form = ExpenseForm(
            initial={'date': today}
        )

    # Expenses for selected month
    expenses = Expense.objects.filter(
        date__year=selected_month.year,
        date__month=selected_month.month
    )

    # Monthly statistics
    statistics = expenses.aggregate(
        total=Sum('amount'),
        count=Count('id')
    )

    total = statistics['total'] or Decimal('0.00')
    count = statistics['count'] or 0

    average = total / count if count else Decimal('0.00')

    # Category report
    category_data = list(
        expenses.values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    category_labels = [
        item['category'] for item in category_data
    ]

    category_values = [
        float(item['total']) for item in category_data
    ]

    # Last six months report
    monthly_labels = []
    monthly_values = []

    for offset in range(5, -1, -1):

        month_index = (
            selected_month.year * 12
            + selected_month.month - 1 - offset
        )

        year = month_index // 12
        month = month_index % 12 + 1

        month_total = Expense.objects.filter(
            date__year=year,
            date__month=month
        ).aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0.00')

        month_date = date(year, month, 1)

        monthly_labels.append(
            month_date.strftime('%b %Y')
        )

        monthly_values.append(float(month_total))

    context = {
        'form': form,
        'expenses': expenses,
        'total': total,
        'count': count,
        'average': average,
        'category_labels': category_labels,
        'category_values': category_values,
        'monthly_labels': monthly_labels,
        'monthly_values': monthly_values,
        'selected_month': selected_month.strftime('%Y-%m'),
        'month_name': selected_month.strftime('%B %Y'),
    }

    return render(request, 'expenses/home.html', context)
