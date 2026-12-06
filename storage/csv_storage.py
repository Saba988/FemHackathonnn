import csv
import os
import tempfile
from pathlib import Path

from config import (
    BOOKINGS_FILE,
    BOOKING_FIELDS,
    CUSTOMERS_FILE,
    CUSTOMER_FIELDS,
    DATA_DIR,
)


class StorageError(Exception):
    """Raised when a CSV record cannot be safely read or saved."""


class CSVStorage:
    def __init__(
        self,
        customers_file: Path = CUSTOMERS_FILE,
        bookings_file: Path = BOOKINGS_FILE,
    ):
        self.customers_file = Path(customers_file)
        self.bookings_file = Path(bookings_file)
        self._ensure_file(self.customers_file, CUSTOMER_FIELDS)
        self._ensure_file(self.bookings_file, BOOKING_FIELDS)

    @staticmethod
    def _ensure_file(path: Path, fields: list[str]) -> None:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                with path.open("w", newline="", encoding="utf-8") as file:
                    csv.DictWriter(file, fieldnames=fields).writeheader()
        except OSError as exc:
            raise StorageError(f"Unable to create storage file {path.name}: {exc}") from exc

    @staticmethod
    def _read(path: Path, fields: list[str]) -> list[dict[str, str]]:
        try:
            with path.open("r", newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames is None or not set(fields).issubset(reader.fieldnames):
                    raise StorageError(f"{path.name} has an invalid or incomplete header.")
                rows = []
                for row in reader:
                    if not row or all(value is None or not value.strip() for value in row.values()):
                        continue
                    if any(row.get(field) is None for field in fields):
                        raise StorageError(f"{path.name} contains an incomplete record.")
                    rows.append({field: row[field] for field in fields})
                return rows
        except (OSError, csv.Error) as exc:
            raise StorageError(f"Unable to read {path.name}: {exc}") from exc

    @staticmethod
    def _write_atomic(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", newline="", encoding="utf-8", dir=path.parent, delete=False
            ) as file:
                temp_path = Path(file.name)
                writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
                writer.writeheader()
                writer.writerows(rows)
            os.replace(temp_path, path)
        except OSError as exc:
            if temp_path and temp_path.exists():
                temp_path.unlink(missing_ok=True)
            raise StorageError(f"Unable to save {path.name}: {exc}") from exc

    def get_customers(self) -> list[dict[str, str]]:
        return self._read(self.customers_file, CUSTOMER_FIELDS)

    def get_bookings(self) -> list[dict[str, str]]:
        return self._read(self.bookings_file, BOOKING_FIELDS)

    def add_customer(self, customer: dict[str, str]) -> None:
        rows = self.get_customers()
        if any(row["customer_id"] == customer["customer_id"] for row in rows):
            raise StorageError("A customer with this ID already exists.")
        rows.append({field: str(customer[field]) for field in CUSTOMER_FIELDS})
        self._write_atomic(self.customers_file, CUSTOMER_FIELDS, rows)

    def add_booking(self, booking: dict[str, str]) -> None:
        rows = self.get_bookings()
        if any(row["booking_id"] == booking["booking_id"] for row in rows):
            raise StorageError("A booking with this ID already exists.")
        rows.append({field: str(booking[field]) for field in BOOKING_FIELDS})
        self._write_atomic(self.bookings_file, BOOKING_FIELDS, rows)

    def update_booking(self, updated: dict[str, str]) -> bool:
        rows = self.get_bookings()
        found = False
        for index, row in enumerate(rows):
            if row["booking_id"] == updated["booking_id"]:
                rows[index] = {field: str(updated[field]) for field in BOOKING_FIELDS}
                found = True
                break
        if found:
            self._write_atomic(self.bookings_file, BOOKING_FIELDS, rows)
        return found


