from services.service_catalog import Service


class CostCalculator:
    def estimate(self, service: Service) -> tuple[int, int]:
        return service.minimum_price, service.maximum_price

