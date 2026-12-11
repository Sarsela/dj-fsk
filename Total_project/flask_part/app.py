from flask import Flask, jsonify, request
from tariffs import get_tariff

app = Flask(__name__)

# Максимально допустимое расстояние
MAX_DISTANCE_KM = 1000.0


@app.post("/api/calculate")
def calculate():
    """
    Принять JSON {delivery_type, distance_km}, вернуть JSON {price, currency}.

    """
    # Проверка на то являются ли полученные данные json
    if not request.is_json:
        return jsonify(error="Content-Type must be application/json"), 400

    data = request.get_json(silent=True) or {}
    delivery_type = data.get("delivery_type")
    distance = data.get("distance_km")

    # Валидация
    if not isinstance(delivery_type, str) or not delivery_type:
        return jsonify(error="Field 'delivery_type' is required (string)"), 400

    if distance is None:
        return jsonify(error="Field 'distance_km' is required"), 400

    try:
        distance = float(distance)
    except (TypeError, ValueError):
        return jsonify(error="Field 'distance_km' must be a number"), 400

    if distance <= 0:
        return jsonify(error="Field 'distance_km' must be > 0"), 400
    if distance > MAX_DISTANCE_KM:
        return jsonify(error=f"Field 'distance_km' must be <= {MAX_DISTANCE_KM}"), 400

    # Выбор тарифа
    tariff = get_tariff(delivery_type)
    if tariff is None:
        return jsonify(error=f"Unknown delivery_type: '{delivery_type}'"), 422

    #Расчёт и ответ
    price = tariff.calculate(distance)
    return jsonify(
        delivery_type=delivery_type,
        distance_km=distance,
        price=price,
        currency="RUB",
    ), 200


@app.get("/health")
def health():
    """Проверка, что Flask паботает"""
    return jsonify(status="ok"), 200


if __name__ == "__main__":
    # Запуск сервера на 127.0.0.1:5001
    app.run(host="127.0.0.1", port=5001)