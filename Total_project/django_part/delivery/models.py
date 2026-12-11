from django.conf import settings
from django.db import models


class DeliveryType(models.Model):
    """Тип доставки (курьера): код для Flask и человекочитаемое название."""

    class Code(models.TextChoices):
        """Допустимые коды типов доставки. Код уходит во Flask."""

        PEDESTRIAN = "pedestrian", "Пеший курьер"
        CAR = "car", "Авто"
        EXPRESS = "express", "Экспресс"

    # Код типа: по нему Flask выбирает тариф в реестре
    code = models.CharField(
        max_length=32,
        choices=Code.choices,
        unique=True,
        verbose_name="Код типа",
    )
    # Человекочитаемое название для UI и админки
    name = models.CharField(max_length=64, verbose_name="Название")

    class Meta:
        verbose_name = "Тип доставки"
        verbose_name_plural = "Типы доставки"
        ordering = ["code"]

    def __str__(self) -> str:
        """Название типа — используется в админке и выпадающих списках."""
        return self.name


class Order(models.Model):
    """Заказ на доставку"""

    class Status(models.TextChoices):
        """Жизненный цикл заказа."""

        NEW = "new", "Новый"
        CALCULATED = "calculated", "Рассчитан"
        ERROR = "error", "Ошибка расчёта"

    # Адрес доставки
    address = models.CharField(max_length=255, verbose_name="Адрес доставки")

    # Расстояние в км
    distance_km = models.DecimalField(
        max_digits=8, decimal_places=2, verbose_name="Расстояние, км"
    )

    # Тип доставки
    delivery_type = models.ForeignKey(
        DeliveryType,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="Тип доставки",
    )

    # Владелец заказа
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
        verbose_name="Пользователь",
    )

    # Статус
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name="Статус",
    )

    # Цена из Flask
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Итоговая стоимость, ₽",
    )

    # Текст ошибки, если Flask недоступен или ответ неверный
    error_message = models.TextField(blank=True, verbose_name="Сообщение об ошибке")

    # Желаемое время доставки
    delivery_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Желаемое время доставки",
    )

    # Дата создания
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создан")

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        """Номер, адрес и статус — для админки и логов."""
        return f"Заказ #{self.pk} — {self.address} [{self.get_status_display()}]"