from dataclasses import dataclass


@dataclass(frozen=True)
class Service:
    category: str
    name: str
    description: str
    image: str
    minimum_price: int
    maximum_price: int


class ServiceCatalog:
    def __init__(self):
        self._services = (
            Service(
                "Electrical Services",
                "Electrical repair & installation",
                "Troubleshooting, switches, lighting and safe household wiring repairs.",
                "electrician.webp",
                1500,
                6500,
            ),
            Service(
                "Plumbing Services",
                "Plumbing repair & fitting",
                "Leaking taps, drain issues, pipe repairs and fixture installation.",
                "plumbing.webp",
                1200,
                7000,
            ),
            Service(
                "AC Repair & Maintenance",
                "AC service & repair",
                "Routine maintenance, cooling checks and common air-conditioner repairs.",
                "ac_repair.webp",
                2500,
                12000,
            ),
            Service(
                "Home Cleaning",
                "Home cleaning service",
                "Reliable general home cleaning for rooms, kitchens and living spaces.",
                "home_cleaning.webp",
                2000,
                9000,
            ),
            Service(
                "Appliance Repair",
                "Home appliance repair",
                "Diagnosis and repair for common household appliances and small faults.",
                "appliance_repair.webp",
                1800,
                10000,
            ),
        )
        self._by_category = {service.category: service for service in self._services}

    def all_services(self) -> tuple[Service, ...]:
        return self._services

    def get(self, category: str) -> Service | None:
        return self._by_category.get(category)

