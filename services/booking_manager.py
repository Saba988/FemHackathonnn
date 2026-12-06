from datetime import datetime, timezone
from uuid import uuid4

from models.booking import Booking
from models.customer import Customer
from services.authentication import AuthenticationManager
from services.service_catalog import Service
from services.service_catalog import ServiceCatalog
from storage.csv_storage import CSVStorage


class BookingManager:
    STATUSES = ("Pending", "Confirmed", "Completed", "Cancelled")
    CANCELLATION_FEE = 0

    def __init__(self, storage: CSVStorage):
        self._storage = storage

    def create(
        self,
        customer: Customer,
        service: Service,
        customer_name: str,
        contact_number: str,
        area: str,
        job_description: str,
        minimum_estimate: int,
        maximum_estimate: int,
    ) -> Booking:
        customer_name = customer_name.strip()
        contact_number = contact_number.strip()
        area, job_description = area.strip(), job_description.strip()
        if not customer_name or not contact_number or not area or not job_description:
            raise ValueError("Complete every required booking field.")
        if not AuthenticationManager.is_valid_contact(contact_number):
            raise ValueError("Enter a valid contact number, including country code if needed.")
        if len(customer_name) > 100 or len(contact_number) > 25:
            raise ValueError("Customer name or contact number exceeds the allowed length.")
        if len(area) > 100 or len(job_description) > 1000:
            raise ValueError("Area or job description exceeds the allowed length.")
        canonical_service = ServiceCatalog().get(service.category)
        if canonical_service != service:
            raise ValueError("Please select a valid service.")
        if minimum_estimate < 0 or maximum_estimate < minimum_estimate:
            raise ValueError("The selected service estimate is invalid.")
        booking = Booking(
            booking_id=f"SH-{uuid4().hex[:10].upper()}",
            customer_id=customer.customer_id,
            customer_name=customer_name,
            contact_number=contact_number,
            service_category=service.category,
            service_name=service.name,
            area=area,
            job_description=job_description,
            minimum_estimate=minimum_estimate,
            maximum_estimate=maximum_estimate,
            cancellation_fee=self.CANCELLATION_FEE,
            booking_date=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            status="Pending",
        )
        self._storage.add_booking(booking.to_record())
        return booking

    def customer_bookings(self, customer_id: str) -> list[Booking]:
        records = (
            record
            for record in self._storage.get_bookings()
            if record["customer_id"] == customer_id
        )
        return sorted(
            (Booking.from_record(record) for record in records),
            key=lambda booking: booking.booking_date,
            reverse=True,
        )

    def all_bookings(self) -> list[Booking]:
        return sorted(
            (Booking.from_record(record) for record in self._storage.get_bookings()),
            key=lambda booking: booking.booking_date,
            reverse=True,
        )

    def update_status(self, booking_id: str, status: str) -> Booking:
        if status not in self.STATUSES:
            raise ValueError("Select a valid booking status.")
        for booking in self.all_bookings():
            if booking.booking_id == booking_id:
                updated = Booking(**{**booking.__dict__, "status": status})
                if not self._storage.update_booking(updated.to_record()):
                    break
                return updated
        raise ValueError("Booking ID was not found.")

    def cancel_customer_booking(self, booking_id: str, customer_id: str) -> Booking:
        for booking in self.customer_bookings(customer_id):
            if booking.booking_id == booking_id:
                if booking.status not in ("Pending", "Confirmed"):
                    raise ValueError("Only pending or confirmed bookings can be cancelled.")
                return self.update_status(booking_id, "Cancelled")
        raise ValueError("Booking ID was not found in your booking history.")
