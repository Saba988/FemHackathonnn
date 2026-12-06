import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from services.authentication import AuthenticationError, AuthenticationManager
from services.booking_manager import BookingManager
from services.calculator import CostCalculator
from services.service_catalog import ServiceCatalog
from storage.csv_storage import CSVStorage


class ApplicationCoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        root = Path(self.temp_dir.name)
        self.storage = CSVStorage(root / "customers.csv", root / "bookings.csv")
        self.auth = AuthenticationManager(self.storage)
        self.manager = BookingManager(self.storage)

    def tearDown(self):
        self.temp_dir.cleanup()

    def register_customer(self, email):
        return self.auth.register("Demo Customer", email, "+92 300 1234567", "demo-pass-123")

    def test_registration_hashes_password_and_rejects_duplicate_email(self):
        customer = self.register_customer("demo@example.com")
        stored = self.storage.get_customers()[0]
        self.assertNotEqual(stored["password_hash"], "demo-pass-123")
        self.assertEqual(self.auth.login("DEMO@example.com", "demo-pass-123"), customer)
        with self.assertRaises(AuthenticationError):
            self.register_customer("demo@example.com")
        with self.assertRaises(AuthenticationError):
            self.auth.login("demo@example.com", "wrong-password")

    def test_booking_is_unique_private_and_status_updates_in_place(self):
        first = self.register_customer("first@example.com")
        second = self.register_customer("second@example.com")
        service = ServiceCatalog().all_services()[0]
        low, high = CostCalculator().estimate(service)
        booking = self.manager.create(
            first, service, first.name, first.contact_number, "Gulshan", "Repair a light switch", low, high
        )
        another = self.manager.create(
            first, service, first.name, first.contact_number, "Gulshan", "Check a wall outlet", low, high
        )
        self.assertTrue(booking.booking_id.startswith("SH-"))
        self.assertNotEqual(booking.booking_id, another.booking_id)
        self.assertEqual(
            {booking.booking_id, another.booking_id},
            {item.booking_id for item in self.manager.customer_bookings(first.customer_id)},
        )
        self.assertEqual([], self.manager.customer_bookings(second.customer_id))
        self.manager.update_status(booking.booking_id, "Confirmed")
        updated = self.manager.all_bookings()
        self.assertEqual(2, len(updated))
        first_record = next(item for item in updated if item.booking_id == booking.booking_id)
        self.assertEqual("Confirmed", first_record.status)
        self.assertEqual(0, first_record.cancellation_fee)
        reloaded = CSVStorage(self.storage.customers_file, self.storage.bookings_file)
        self.assertEqual(2, len(reloaded.get_bookings()))

    def test_rejects_invalid_contact_service_and_status(self):
        customer = self.register_customer("demo@example.com")
        service = ServiceCatalog().all_services()[0]
        with self.assertRaises(ValueError):
            self.manager.create(customer, service, customer.name, "bad", "Gulshan", "Repair", 1, 2)
        with self.assertRaises(ValueError):
            self.manager.create(customer, service, customer.name, customer.contact_number, "Gulshan", "Repair", 2, 1)
        with self.assertRaises(ValueError):
            self.manager.update_status("SH-NOT-REAL", "Unknown")

    def test_customer_can_only_cancel_their_own_active_booking(self):
        first = self.register_customer("first@example.com")
        second = self.register_customer("second@example.com")
        service = ServiceCatalog().all_services()[0]
        low, high = CostCalculator().estimate(service)
        booking = self.manager.create(
            first, service, first.name, first.contact_number, "Gulshan", "Repair a light switch", low, high
        )
        with self.assertRaises(ValueError):
            self.manager.cancel_customer_booking(booking.booking_id, second.customer_id)
        cancelled = self.manager.cancel_customer_booking(booking.booking_id, first.customer_id)
        self.assertEqual("Cancelled", cancelled.status)
        self.assertEqual(0, cancelled.cancellation_fee)

    def test_admin_credentials_are_read_from_environment(self):
        with patch.dict(
            os.environ,
            {
                "SAHULAT_ADMIN_USERNAME": " demo-admin ",
                "SAHULAT_ADMIN_PASSWORD": "safe-demo-pass",
            },
        ):
            self.assertTrue(self.auth.admin_is_configured)
            self.assertTrue(self.auth.verify_admin("demo-admin", "safe-demo-pass"))
            self.assertFalse(self.auth.verify_admin("demo-admin", "wrong"))
        with patch.dict(
            os.environ,
            {"SAHULAT_ADMIN_USERNAME": "", "SAHULAT_ADMIN_PASSWORD": ""},
        ):
            self.assertFalse(self.auth.admin_is_configured)
            self.assertFalse(self.auth.verify_admin("demo-admin", "safe-demo-pass"))


if __name__ == "__main__":
    unittest.main()
