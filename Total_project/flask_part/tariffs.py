from abc import ABC, abstractmethod


class BaseTariff(ABC):
    """Базовый абстрактный тариф."""

    code: str = ""

    @abstractmethod
    def calculate(self, distance_km: float) -> float:
        """Вернуть стоимость доставки в рублях."""
        raise NotImplementedError


class PedestrianTariff(BaseTariff):
    """Пеший курьер: 50 ₽ базовая + 30 ₽/км."""
    code = "pedestrian"

    def calculate(self, distance_km: float) -> float:
        return round(50.0 + 30.0 * distance_km, 2)


class CarTariff(BaseTariff):
    """Авто: 100 ₽ базовая + 25 ₽/км, минимум 200 ₽."""
    code = "car"

    def calculate(self, distance_km: float) -> float:
        return round(max(200.0, 100.0 + 25.0 * distance_km), 2)


class ExpressTariff(BaseTariff):
    """Экспресс: 200 ₽ базовая + 60 ₽/км, коэффициент срочности 1.5."""
    code = "express"

    def calculate(self, distance_km: float) -> float:
        return round((200.0 + 60.0 * distance_km) * 1.5, 2)


TARIFF_REGISTRY: dict[str, type[BaseTariff]] = {
    PedestrianTariff.code: PedestrianTariff,
    CarTariff.code: CarTariff,
    ExpressTariff.code: ExpressTariff,
}


def get_tariff(code: str) -> BaseTariff | None:
    tariff_cls = TARIFF_REGISTRY.get(code)
    return tariff_cls() if tariff_cls else None