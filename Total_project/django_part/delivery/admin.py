"""Регистрация моделей в админке + авто-расчёт при сохранении заказа."""

from django.contrib import admin, messages

from .models import DeliveryType, Order
from .services import FlaskCalcError, calculate_price


@admin.register(DeliveryType)
class DeliveryTypeAdmin(admin.ModelAdmin):
    """Справочник типов доставки: код + название."""

    list_display = ("code", "name")
    search_fields = ("code", "name")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Заказы: список, фильтры, авто-расчёт при сохранении, action пересчёта."""

    list_display = (
        "id", "user", "address", "delivery_type",
        "distance_km", "delivery_at", "status", "price", "created_at",
    )
    list_filter = ("status", "delivery_type", "user")
    search_fields = ("address", "user__username", "user__email")
    readonly_fields = ("status", "price", "error_message", "created_at")
    actions = ("recalculate_orders",)

    def save_model(self, request, obj, form, change):
        """При сохранении заказа — сразу запросить расчёт во Flask."""
        super().save_model(request, obj, form, change)

        try:
            price = calculate_price(obj.delivery_type.code, obj.distance_km)
        except FlaskCalcError as exc:
            # Ошибка сети/ответа — статус error
            obj.status = Order.Status.ERROR
            obj.error_message = str(exc)
            obj.price = None
            obj.save(update_fields=["status", "error_message", "price"])
            messages.error(
                request,
                f"Не удалось рассчитать стоимость заказа #{obj.pk}: {exc}",
            )
        else:
            # Сохраняем цену и статус
            obj.status = Order.Status.CALCULATED
            obj.price = price
            obj.error_message = ""
            obj.save(update_fields=["status", "price", "error_message"])
            messages.success(
                request,
                f"Стоимость заказа #{obj.pk} рассчитана: {price:.2f} ₽",
            )

    @admin.action(description="Пересчитать стоимость через Flask")
    def recalculate_orders(self, request, queryset):
        """Пересчёт выбранных заказов через Flask."""
        ok = failed = 0
        for order in queryset:
            try:
                price = calculate_price(order.delivery_type.code, order.distance_km)
            except FlaskCalcError as exc:
                order.status = Order.Status.ERROR
                order.error_message = str(exc)
                order.price = None
                order.save(update_fields=["status", "error_message", "price"])
                failed += 1
            else:
                order.status = Order.Status.CALCULATED
                order.price = price
                order.error_message = ""
                order.save(update_fields=["status", "price", "error_message"])
                ok += 1

        if ok:
            self.message_user(request, f"Успешно пересчитано: {ok}", messages.SUCCESS)
        if failed:
            self.message_user(request, f"Ошибок: {failed}", messages.WARNING)