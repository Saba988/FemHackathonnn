from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    customer_id: str
    name: str
    email: str
    contact_number: str
    password_hash: str
    created_at: str

    @classmethod
    def from_record(cls, record: dict[str, str]) -> "Customer":
        return cls(**{field: record[field] for field in cls.__dataclass_fields__})

