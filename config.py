from pathlib import Path

APP_NAME = "SAHULAT"
ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
IMAGE_DIR = ROOT_DIR / "assets" / "images"
CUSTOMERS_FILE = DATA_DIR / "customers.csv"
BOOKINGS_FILE = DATA_DIR / "bookings.csv"

CUSTOMER_FIELDS = [
    "customer_id",
    "name",
    "email",
    "contact_number",
    "password_hash",
    "created_at",
]

BOOKING_FIELDS = [
    "booking_id",
    "customer_id",
    "customer_name",
    "contact_number",
    "service_category",
    "service_name",
    "area",
    "job_description",
    "minimum_estimate",
    "maximum_estimate",
    "cancellation_fee",
    "booking_date",
    "status",
]

PRIMARY_BLUE = "#2563EB"
DARK_BLUE = "#1E3A8A"
PRIMARY_GREEN = "#16A34A"
SOFT_GREEN = "#DCFCE7"
BACKGROUND = "#F8FAFC"

