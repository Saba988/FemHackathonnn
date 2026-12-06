from dataclasses import dataclass


@dataclass(frozen=True)
class Booking:
    booking_id: str
    customer_id: str
    customer_name: str
    contact_number: str
    service_category: str
    service_name: str
    area: str
    job_description: str
    minimum_estimate: int
    maximum_estimate: int
    cancellation_fee: int
    booking_date: str
    status: str

    @classmethod
    def from_record(cls, record: dict[str, str]) -> "Booking":
        values = dict(record)
        for field in ("minimum_estimate", "maximum_estimate", "cancellation_fee"):
            values[field] = int(values[field])
        return cls(**{field: values[field] for field in cls.__dataclass_fields__})

    def to_record(self) -> dict[str, str]:
        return {key: str(value) for key, value in self.__dict__.items()}

