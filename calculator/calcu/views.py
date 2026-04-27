from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum
from decimal import Decimal, InvalidOperation
from .models import Income, Expenses, User, Budget

# Create your views here.

def income_list(request):
    user_id = request.session.get('calcu_user_id')
    # Redirect anonymous users on GET
    if request.method == 'GET' and not user_id:
        return redirect('login')

    # Handle create and delete actions via POST
    if request.method == 'POST':
        # delete action (single-item form)
        delete_id = request.POST.get('delete_id')
        if delete_id:
            user_id = request.session.get('calcu_user_id')
            if not user_id:
                messages.error(request, 'Must be logged in to delete')
                return redirect('login')
            Income.objects.filter(pk=delete_id, owner__userid=user_id).delete()
            return redirect('income_list')

        # edit action
        if request.POST.get('action') == 'edit':
            edit_id = request.POST.get('edit_id')
            edit_amount = request.POST.get('edit_amount')
            if edit_id and edit_amount:
                try:
                    user_id = request.session.get('calcu_user_id')
                    if not user_id:
                        messages.error(request, 'Must be logged in to edit')
                        return redirect('login')
                    obj = Income.objects.filter(pk=edit_id, owner__userid=user_id).first()
                    if obj:
                        obj.amount = edit_amount
                        obj.save()
                except Exception:
                    pass
            return redirect('income_list')

        # create action
        amount = request.POST.get('amount')
        if amount:
            # require login to create
            user_id = request.session.get('calcu_user_id')
            if not user_id:
                messages.info(request, 'Please log in to add income.')
                return redirect('login')
            try:
                owner = User.objects.filter(userid=user_id).first()
                Income.objects.create(amount=amount, owner=owner)
            except Exception:
                pass
        return redirect('income_list')
    # user_id already set above for GET; for POST flows ensure we read session again
    user_id = request.session.get('calcu_user_id')
    if user_id:
        incomes = Income.objects.filter(owner__userid=user_id).order_by('-incomeid')
    else:
        # do not expose any incomes to anonymous users
        incomes = Income.objects.none()
    return render(request, 'income.html', {'incomes': incomes})


def expenses_list(request):
    user_id = request.session.get('calcu_user_id')
    # Redirect anonymous users on GET
    if request.method == 'GET' and not user_id:
        return redirect('login')

    # Handle create, edit, and delete via POST (similar to income_list)
    if request.method == 'POST':
        # delete
        delete_id = request.POST.get('delete_id')
        if delete_id:
            user_id = request.session.get('calcu_user_id')
            if not user_id:
                messages.error(request, 'Must be logged in to delete')
                return redirect('login')
            # fetch the expense so we can adjust any matching budget.spent
            exp = Expenses.objects.filter(pk=delete_id, owner__userid=user_id).first()
            if exp:
                try:
                    bd = Budget.objects.filter(owner__userid=user_id, name__iexact=(exp.category or '')).first()
                    if bd:
                        bd.spent = (bd.spent or Decimal('0')) - (exp.amount or Decimal('0'))
                        if bd.spent < 0:
                            bd.spent = Decimal('0')
                        bd.save()
                except Exception:
                    pass
                exp.delete()
            return redirect('expenses_list')

        # edit
        if request.POST.get('action') == 'edit':
            edit_id = request.POST.get('edit_id')
            edit_amount = request.POST.get('edit_amount')
            edit_category = request.POST.get('edit_category')
            if edit_id and (edit_amount or edit_category):
                try:
                    user_id = request.session.get('calcu_user_id')
                    if not user_id:
                        messages.error(request, 'Must be logged in to edit')
                        return redirect('login')
                    obj = Expenses.objects.filter(pk=edit_id, owner__userid=user_id).first()
                    if obj:
                        old_amount = obj.amount or Decimal('0')
                        old_category = obj.category or ''
                        # determine new values
                        new_amount = old_amount
                        if edit_amount:
                            try:
                                new_amount = Decimal(edit_amount)
                            except InvalidOperation:
                                new_amount = old_amount
                        new_category = old_category
                        if edit_category:
                            new_category = edit_category

                        # update budgets: if category changed, move spent; otherwise adjust delta
                        try:
                            if old_category.lower() != (new_category or '').lower():
                                old_bd = Budget.objects.filter(owner__userid=user_id, name__iexact=old_category).first()
                                if old_bd:
                                    old_bd.spent = (old_bd.spent or Decimal('0')) - old_amount
                                    if old_bd.spent < 0:
                                        old_bd.spent = Decimal('0')
                                    old_bd.save()
                                new_bd = Budget.objects.filter(owner__userid=user_id, name__iexact=new_category).first()
                                if new_bd:
                                    new_bd.spent = (new_bd.spent or Decimal('0')) + new_amount
                                    new_bd.save()
                            else:
                                bd = Budget.objects.filter(owner__userid=user_id, name__iexact=old_category).first()
                                if bd:
                                    delta = new_amount - old_amount
                                    bd.spent = (bd.spent or Decimal('0')) + delta
                                    if bd.spent < 0:
                                        bd.spent = Decimal('0')
                                    bd.save()
                        except Exception:
                            pass

                        # persist expense changes
                        obj.amount = new_amount
                        obj.category = new_category
                        obj.save()
                except Exception:
                    pass
            return redirect('expenses_list')

        # create
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        if amount and category:
            user_id = request.session.get('calcu_user_id')
            if not user_id:
                messages.info(request, 'Please log in to add expenses.')
                return redirect('login')
            try:
                owner = User.objects.filter(userid=user_id).first()
                # convert amount to Decimal
                try:
                    dec_amount = Decimal(amount)
                except InvalidOperation:
                    dec_amount = Decimal('0')
                exp = Expenses.objects.create(amount=dec_amount, category=category, owner=owner)
                # increment matching budget.spent if exists
                try:
                    bd = Budget.objects.filter(owner__userid=user_id, name__iexact=(category or '')).first()
                    if bd:
                        bd.spent = (bd.spent or Decimal('0')) + dec_amount
                        bd.save()
                except Exception:
                    pass
            except Exception:
                pass
        return redirect('expenses_list')
    # ensure session read for rendering
    user_id = request.session.get('calcu_user_id')
    if user_id:
        expenses = Expenses.objects.filter(owner__userid=user_id).order_by('-expensesid')
    else:
        # do not expose any expenses to anonymous users
        expenses = Expenses.objects.none()
    # attach matched budget name (case-insensitive match by category -> budget.name)
    if user_id:
        # build a mapping of budget names lowercase -> Budget
        user_budgets = Budget.objects.filter(owner__userid=user_id)
        budget_map = {b.name.lower(): b for b in user_budgets}
        expenses_list = list(expenses)
        for e in expenses_list:
            matched = budget_map.get((e.category or '').lower())
            e.matched_budget = matched.name if matched else None
        expenses = expenses_list
    return render(request, 'expenses.html', {'expenses': expenses})


def home(request):
    # show incomes and expenses on the homepage
    user_id = request.session.get('calcu_user_id')
    # Redirect anonymous users to login
    if not user_id:
        return redirect('login')
    incomes = Income.objects.filter(owner__userid=user_id).order_by('-incomeid')
    expenses = Expenses.objects.filter(owner__userid=user_id).order_by('-expensesid')
    # include budgets for the dashboard
    budgets_qs = Budget.objects.filter(owner__userid=user_id).order_by('-budgetid')

    totals = incomes.aggregate(total_income=Sum('amount'))
    total_income = totals.get('total_income') or 0
    totals_e = expenses.aggregate(total_expenses=Sum('amount'))
    total_expenses = totals_e.get('total_expenses') or 0
    net = total_income - total_expenses

    budgets = []
    if user_id:
        for b in budgets_qs:
            spent_total = Expenses.objects.filter(owner__userid=user_id, category__iexact=b.name).aggregate(total_spent=Sum('amount'))
            spent = spent_total.get('total_spent') or 0
            remaining = b.amount - spent
            net_after = net - spent
            budgets.append({'budget': b, 'spent': spent, 'remaining': remaining, 'net_after': net_after})
    else:
        budgets = []
    return render(request, 'home.html', {
        'incomes': incomes,
        'expenses': expenses,
        'budgets': budgets,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'net': net,
    })


def budgets(request):
    user_id = request.session.get('calcu_user_id')
    # Redirect anonymous users on GET
    if request.method == 'GET' and not user_id:
        return redirect('login')

    if request.method == 'POST':
        # delete
        delete_id = request.POST.get('delete_id')
        if delete_id:
            user_id = request.session.get('calcu_user_id')
            if not user_id:
                messages.error(request, 'Must be logged in to delete')
                return redirect('login')
            Budget.objects.filter(pk=delete_id, owner__userid=user_id).delete()
            return redirect('budgets')

        # edit
        if request.POST.get('action') == 'edit':
            edit_id = request.POST.get('edit_id')
            edit_name = request.POST.get('edit_name')
            edit_amount = request.POST.get('edit_amount')
            if edit_id and (edit_name or edit_amount):
                try:
                    user_id = request.session.get('calcu_user_id')
                    if not user_id:
                        messages.error(request, 'Must be logged in to edit')
                        return redirect('login')
                    obj = Budget.objects.filter(pk=edit_id, owner__userid=user_id).first()
                    if obj:
                        if edit_name:
                            obj.name = edit_name
                        if edit_amount:
                            obj.amount = edit_amount
                        obj.save()
                except Exception:
                    pass
            return redirect('budgets')

        # create
        name = request.POST.get('name')
        amount = request.POST.get('amount')
        if name and amount:
            user_id = request.session.get('calcu_user_id')
            if not user_id:
                messages.info(request, 'Please log in to add budgets.')
                return redirect('login')
            try:
                owner = User.objects.filter(userid=user_id).first()
                Budget.objects.create(name=name, amount=amount, owner=owner)
            except Exception:
                pass
        return redirect('budgets')

    # GET rendering
    user_id = request.session.get('calcu_user_id')
    if user_id:
        budgets_qs = Budget.objects.filter(owner__userid=user_id).order_by('-budgetid')
        budgets = []
        totals = Income.objects.filter(owner__userid=user_id).aggregate(total_income=Sum('amount'))
        total_income = totals.get('total_income') or 0
        totals_e = Expenses.objects.filter(owner__userid=user_id).aggregate(total_expenses=Sum('amount'))
        total_expenses = totals_e.get('total_expenses') or 0
        net = total_income - total_expenses
        for b in budgets_qs:
            spent_total = Expenses.objects.filter(owner__userid=user_id, category__iexact=b.name).aggregate(total_spent=Sum('amount'))
            spent = spent_total.get('total_spent') or 0
            remaining = b.amount - spent
            net_after = net - spent
            budgets.append({'budget': b, 'spent': spent, 'remaining': remaining, 'net_after': net_after})
    else:
        budgets = []
    return render(request, 'budgets.html', {'budgets': budgets, 'net': net})


def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        if name and email and password:
            if User.objects.filter(email=email).exists():
                messages.error(request, 'Email already registered')
            else:
                user = User.objects.create(name=name, email=email, password=password)
                request.session['calcu_user_id'] = user.userid
                messages.success(request, 'Registration successful')
                return redirect('home')
    return render(request, 'register.html')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = User.objects.filter(email=email, password=password).first()
        if user:
            request.session['calcu_user_id'] = user.userid
            messages.success(request, f'Welcome, {user.name}')
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'login.html')


def logout_view(request):
    request.session.pop('calcu_user_id', None)
    messages.info(request, 'Logged out')
    return redirect('home')
