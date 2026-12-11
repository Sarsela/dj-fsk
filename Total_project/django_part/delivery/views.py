"""Представления: главная, регистрация, список заказов, создание, удаление."""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_GET, require_POST

from .models import DeliveryType, Order
from .services import FlaskCalcError, calculate_price


def index(request):
    """Главная страница"""
    return render(request, "delivery/index.html")


def register(request):
    """Регистрация: имя + пароль, затем автоматический вход."""
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("order-list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
@require_GET
def order_list(request):
    """Список заказов текущего пользователя + типы доставки для формы."""
    return render(request, "delivery/order_list.html", {
        "orders": (
            Order.objects
            .filter(user=request.user)
            .select_related("delivery_type")
        ),
        "delivery_types": DeliveryType.objects.all(),
    })


@login_required
@require_POST
def order_delete(request, pk):
    """Удалить свой заказ"""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    order.delete()
    messages.success(request, f"Заказ #{pk} удалён")
    return redirect("order-list")


@login_required
@require_POST
def order_create_and_calc(request):
    """
    Создание заказа

    """
    # Чтение полей формы
    address = request.POST.get("address", "").strip()
    distance = request.POST.get("distance_km", "").strip()
    delivery_type_id = request.POST.get("delivery_type")
    delivery_at_raw = request.POST.get("delivery_at", "").strip()

    # Тип доставки обязателен
    delivery_type = get_object_or_404(DeliveryType, pk=delivery_type_id)

    # Расстояние должно быть числом
    try:
        distance_val = float(distance)
    except ValueError:
        messages.error(request, "Расстояние должно быть числом")
        return redirect("order-list")

    # Дата/время доставки
    delivery_at = None
    if delivery_at_raw:
        delivery_at = parse_datetime(delivery_at_raw)
        if delivery_at is None:
            messages.error(request, "Некорректная дата/время доставки")
            return redirect("order-list")
        if timezone.is_naive(delivery_at):
            delivery_at = timezone.make_aware(delivery_at)
        if delivery_at < timezone.now():
            messages.error(request, "Время доставки не может быть в прошлом")
            return redirect("order-list")

    # Создание заказа
    order = Order.objects.create(
        user=request.user,
        address=address,
        distance_km=distance_val,
        delivery_type=delivery_type,
        delivery_at=delivery_at,
        status=Order.Status.NEW,
    )

    # Вызов Flask и обработка результата
    try:
        price = calculate_price(delivery_type.code, distance_val)
    except FlaskCalcError as exc:
        # невалидный ответ — статус error
        order.status = Order.Status.ERROR
        order.error_message = str(exc)
        order.save(update_fields=["status", "error_message"])
        messages.error(request, f"Ошибка расчёта: {exc}")
    else:
        # Сохранение цены и изменение статуса
        order.status = Order.Status.CALCULATED
        order.price = price
        order.error_message = ""
        order.save(update_fields=["status", "price", "error_message"])
        messages.success(request, f"Заказ создан. Стоимость: {price:.2f} ₽")

    return redirect("order-list")