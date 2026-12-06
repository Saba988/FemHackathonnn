import hashlib
import hmac
import os
import re
import secrets
from datetime import datetime, timezone
from uuid import uuid4

from models.customer import Customer
from storage.csv_storage import CSVStorage


class AuthenticationError(ValueError):
    pass


class AuthenticationManager:
    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    _CONTACT_PATTERN = re.compile(r"^\+?[0-9][0-9\s()-]{7,18}[0-9]$")

    def __init__(self, storage: CSVStorage):
        self._storage = storage

    @property
    def admin_is_configured(self) -> bool:
        return bool(
            os.getenv("SAHULAT_ADMIN_USERNAME", "").strip()
            and os.getenv("SAHULAT_ADMIN_PASSWORD", "")
        )

    @classmethod
    def is_valid_contact(cls, contact_number: str) -> bool:
        contact_number = contact_number.strip()
        digits = sum(character.isdigit() for character in contact_number)
        return bool(cls._CONTACT_PATTERN.fullmatch(contact_number)) and 9 <= digits <= 15

    @staticmethod
    def _hash_password(password: str, salt: bytes | None = None) -> str:
        salt = salt or secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
        return f"{salt.hex()}:{digest.hex()}"

    @staticmethod
    def _verify_password(password: str, encoded: str) -> bool:
        try:
            salt_hex, expected = encoded.split(":", 1)
            actual = AuthenticationManager._hash_password(password, bytes.fromhex(salt_hex))
            return hmac.compare_digest(actual.split(":", 1)[1], expected)
        except (ValueError, TypeError):
            return False

    def register(
        self, name: str, email: str, contact_number: str, password: str
    ) -> Customer:
        name, email = name.strip(), email.strip().lower()
        contact_number = contact_number.strip()
        if not name or not email or not contact_number or not password:
            raise AuthenticationError("Complete every required field.")
        if len(name) > 100:
            raise AuthenticationError("Name must be 100 characters or fewer.")
        if not self._EMAIL_PATTERN.fullmatch(email):
            raise AuthenticationError("Enter a valid email address.")
        if not self.is_valid_contact(contact_number):
            raise AuthenticationError("Enter a valid contact number, including country code if needed.")
        if len(password) < 8:
            raise AuthenticationError("Password must contain at least 8 characters.")
        if any(row["email"].lower() == email for row in self._storage.get_customers()):
            raise AuthenticationError("An account with this email already exists.")
        customer = Customer(
            customer_id=uuid4().hex,
            name=name,
            email=email,
            contact_number=contact_number,
            password_hash=self._hash_password(password),
            created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )
        self._storage.add_customer(customer.__dict__)
        return customer

    def login(self, email: str, password: str) -> Customer:
        email = email.strip().lower()
        if not email or not password:
            raise AuthenticationError("Enter your email and password.")
        for record in self._storage.get_customers():
            if record["email"].lower() == email and self._verify_password(
                password, record["password_hash"]
            ):
                return Customer.from_record(record)
        raise AuthenticationError("Email or password is incorrect.")

    def verify_admin(self, username: str, password: str) -> bool:
        expected_user = os.getenv("SAHULAT_ADMIN_USERNAME", "").strip()
        expected_password = os.getenv("SAHULAT_ADMIN_PASSWORD", "")
        if not expected_user or not expected_password:
            return False
        return hmac.compare_digest(username.strip(), expected_user) and hmac.compare_digest(
            password, expected_password
        )

