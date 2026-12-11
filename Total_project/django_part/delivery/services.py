"""HTTP-клиент к Flask-сервису расчёта. Единственная точка интеграции."""

import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class FlaskCalcError(Exception):
    """Ошибка при обращении к Flask-сервису"""


def calculate_price(delivery_type_code: str, distance_km: float) -> float:
    """
    Отправка запроса во Flask и возвращение рассчитанную цену.
    """
    # Адрес Flask
    url = settings.FLASK_CALC_URL
    timeout = settings.FLASK_TIMEOUT

    # Тело запроса
    payload = {
        "delivery_type": delivery_type_code,
        "distance_km": float(distance_km),
    }

    # Сетевой вызов
    try:
        resp = requests.post(url, json=payload, timeout=timeout)
    except requests.RequestException as exc:
        logger.warning("Flask network error: %s", exc)
        raise FlaskCalcError(f"Сервис расчёта недоступен: {exc}") from exc

    # Flask вернул не 200
    if resp.status_code != 200:
        try:
            detail = resp.json().get("error", resp.text)
        except ValueError:
            detail = resp.text
        raise FlaskCalcError(
            f"Сервис расчёта вернул ошибку {resp.status_code}: {detail}"
        )

    # Валидация тела ответа
    try:
        data = resp.json()
        price = float(data["price"])
    except (ValueError, KeyError, TypeError) as exc:
        raise FlaskCalcError(
            f"Некорректный ответ сервиса расчёта: {resp.text}"
        ) from exc

    if price < 0:
        raise FlaskCalcError(f"Сервис вернул отрицательную цену: {price}")

    return price