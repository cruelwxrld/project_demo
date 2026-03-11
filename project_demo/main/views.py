from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Q, Max
from .models import Users, Products, Supplier, Units, ProductCategory, Manufacturer
from .forms import LoginForm


def user_login(request):
    """Авторизация пользователя"""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            try:
                user = Users.objects.get(email=email)
                if user.passwd == password:
                    request.session['is_guest'] = False
                    request.session['user_id'] = user.id
                    request.session['user_email'] = user.email
                    request.session['user_name'] = f"{user.surname} {user.name} {user.father_name}".strip()
                    request.session['user_role'] = user.role.id
                    return redirect('main:index')
                else:
                    messages.error(request, 'Неверный логин или пароль!')
            except Users.DoesNotExist:
                messages.error(request, 'Пользователь с таким email не найден')
    else:
        form = LoginForm()
    return render(request, 'authorization.html', {'form': form})


def guest_login(request):
    """Вход как гость"""
    request.session['is_guest'] = True
    return redirect('main:index')


def user_logout(request):
    """Выход из системы"""
    request.session.flush()
    return redirect('main:login')


def index(request):
    """Главная страница со списком товаров"""
    user_role = request.session.get('user_role')
    is_guest = request.session.get('is_guest', False)
    user_name = request.session.get('user_name')

    search_query = request.GET.get('search', '')
    supplier_filter = request.GET.get('supplier', '')
    sort_by = request.GET.get('sort', 'name')
    sort_order = request.GET.get('order', 'asc')

    products = Products.objects.all().select_related(
        'category', 'manufacturer', 'supplier', 'unit'
    )

    if search_query and not is_guest and user_role in [1, 2]:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(article__icontains=search_query) |
            Q(manufacturer__name__icontains=search_query) |
            Q(supplier__name__icontains=search_query) |
            Q(category__category__icontains=search_query)
        )

    if supplier_filter and supplier_filter != 'all' and not is_guest and user_role in [1, 2]:
        products = products.filter(supplier_id=supplier_filter)

    if not is_guest and user_role in [1, 2]:
        if sort_by == 'stock':
            sort_field = 'amount'
        elif sort_by == 'price':
            sort_field = 'price'
        else:
            sort_field = 'name'

        if sort_order == 'desc':
            sort_field = f'-{sort_field}'

        products = products.order_by(sort_field)

    products_with_discount = []
    for product in products:
        discounted_price = product.price
        if product.discount and product.discount > 0:
            discounted_price = product.price * (100 - product.discount) / 100

        products_with_discount.append({
            'id': product.id,
            'name': product.name,
            'description': product.description,
            'price': product.price,
            'discount': product.discount,
            'amount': product.amount,
            'photo': product.photo,
            'category': product.category,
            'manufacturer': product.manufacturer,
            'supplier': product.supplier,
            'unit': product.unit,
            'discounted_price': discounted_price
        })

    suppliers = Supplier.objects.all()

    context = {
        'products': products_with_discount,
        'total_products': len(products_with_discount),
        'suppliers': suppliers,
        'search_query': search_query,
        'selected_supplier': supplier_filter,
        'current_sort': sort_by,
        'current_order': sort_order,
        'user_name': user_name,
        'is_guest': is_guest,
        'user_role': user_role,
    }
    return render(request, 'main/index.html', context)


def product_add(request):
    """Добавление нового товара (только администратор)"""
    if request.session.get('user_role') != 1:
        messages.error(request, 'Доступ запрещен')
        return redirect('main:index')
    return render(request, 'main/product_form.html', {'action': 'add'})


def product_edit(request, product_id):
    """Редактирование товара (только администратор)"""
    if request.session.get('user_role') != 1:
        messages.error(request, 'Доступ запрещен')
        return redirect('main:index')
    return render(request, 'main/product_form.html', {'action': 'edit', 'product_id': product_id})


def product_delete(request, product_id):
    """Удаление товара (только администратор)"""
    if request.session.get('user_role') != 1:
        messages.error(request, 'Доступ запрещен')
        return redirect('main:index')

    from .models import Products, ProductsInOrders

    try:
        product = Products.objects.get(id=product_id)

        if ProductsInOrders.objects.filter(product_id=product_id).exists():
            messages.error(request, 'Товар нельзя удалить, так как он присутствует в заказах')
            return redirect('main:index')

        product.delete()
        messages.success(request, f'Товар "{product.name}" успешно удален')

    except Products.DoesNotExist:
        messages.error(request, 'Товар не найден')
    except Exception as e:
        messages.error(request, f'Ошибка при удалении: {str(e)}')

    return redirect('main:index')


def product_add(request):
    """Добавление нового товара (только администратор)"""
    if request.session.get('user_role') != 1:
        messages.error(request, 'Доступ запрещен')
        return redirect('main:index')

    if request.method == 'POST':
        try:
            name = request.POST.get('name')
            category_id = request.POST.get('category')
            description = request.POST.get('description')
            manufacturer_id = request.POST.get('manufacturer')
            supplier_id = request.POST.get('supplier')
            price = request.POST.get('price')
            unit_id = request.POST.get('unit')
            amount = request.POST.get('amount')
            discount = request.POST.get('discount')

            import random
            article = f"ART-{random.randint(1000, 9999)}"

            max_id = Products.objects.aggregate(Max('id'))['id__max']
            if max_id is None:
                max_id = 0
            new_id = max_id + 1

            product = Products(
                id=new_id,
                name=name,
                description=description,
                price=price,
                amount=amount if amount else 0,
                discount=discount if discount else 0,
                article=article
            )

            if category_id and category_id != '':
                product.category_id = category_id
            if manufacturer_id and manufacturer_id != '':
                product.manufacturer_id = manufacturer_id
            if supplier_id and supplier_id != '':
                product.supplier_id = supplier_id
            if unit_id and unit_id != '':
                product.unit_id = unit_id

            product.save()
            messages.success(request, 'Товар успешно добавлен')
            return redirect('main:index')

        except Exception as e:
            messages.error(request, f'Ошибка при добавлении: {str(e)}')
            import traceback
            traceback.print_exc()

    categories = ProductCategory.objects.all()
    manufacturers = Manufacturer.objects.all()
    suppliers = Supplier.objects.all()
    units = Units.objects.all()

    context = {
        'action': 'add',
        'categories': categories,
        'manufacturers': manufacturers,
        'suppliers': suppliers,
        'units': units,
    }
    return render(request, 'main/product_form.html', context)


def product_edit(request, product_id):
    """Редактирование товара (только администратор)"""
    if request.session.get('user_role') != 1:
        messages.error(request, 'Доступ запрещен')
        return redirect('main:index')

    try:
        product = Products.objects.get(id=product_id)
    except Products.DoesNotExist:
        messages.error(request, 'Товар не найден')
        return redirect('main:index')

    if request.method == 'POST':
        try:
            product.name = request.POST.get('name')
            product.description = request.POST.get('description')
            product.price = request.POST.get('price')
            product.amount = request.POST.get('amount')
            product.discount = request.POST.get('discount')

            category_id = request.POST.get('category')
            manufacturer_id = request.POST.get('manufacturer')
            supplier_id = request.POST.get('supplier')
            unit_id = request.POST.get('unit')

            if category_id and category_id != '':
                product.category_id = category_id
            if manufacturer_id and manufacturer_id != '':
                product.manufacturer_id = manufacturer_id
            if supplier_id and supplier_id != '':
                product.supplier_id = supplier_id
            if unit_id and unit_id != '':
                product.unit_id = unit_id

            product.save()
            messages.success(request, 'Товар успешно обновлен')
            return redirect('main:index')

        except Exception as e:
            messages.error(request, f'Ошибка при обновлении: {str(e)}')

    categories = ProductCategory.objects.all()
    manufacturers = Manufacturer.objects.all()
    suppliers = Supplier.objects.all()
    units = Units.objects.all()

    context = {
        'action': 'edit',
        'product': product,
        'categories': categories,
        'manufacturers': manufacturers,
        'suppliers': suppliers,
        'units': units,
    }
    return render(request, 'main/product_form.html', context)