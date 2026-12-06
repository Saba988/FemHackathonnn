# SAHULAT

**Smart Home Services Booking & Cost Estimator** — a simple Streamlit prototype for exploring home services, estimating illustrative costs, and managing service requests.

## Problem statement

Arranging routine household repairs can be confusing when service options, expected costs, and request status are unclear. SAHULAT brings five common home-service categories and a transparent estimate range into one easy-to-use booking flow. It is a hackathon demonstration, not a provider marketplace or an official Sahulat product.

## Features

- Separate customer and admin portals with basic account authentication.
- Customer registration, secure password hashing, and login by email.
- Electrical, plumbing, AC, home-cleaning, and appliance-repair service cards with locally stored illustrations.
- PKR estimate ranges shown before a request is submitted.
- Booking IDs, customer-only booking history, and cancellation for Pending or Confirmed bookings.
- Admin booking search, status filtering, live dashboard counts, and status updates.
- English and Roman Urdu interface text.
- Persistent CSV files; no database, payment gateway, or external service integration.

## Technology

Python 3.10+, Streamlit, Pandas, Python standard library, and CSV.

## Project layout

```text
SAHULAT/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── assets/images/          # Original local WebP service illustrations
├── data/
│   ├── bookings.csv
│   └── customers.csv
├── models/                 # Customer and Booking records
├── services/               # Authentication, catalog, estimates, booking logic, translations
└── storage/                # Atomic CSV persistence
```

## Install and run

1. Install Python 3.10 or later.
2. From the project folder, install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Configure the admin login in the environment. These are demo credentials that you choose; the application does not include a built-in administrator password:

   ```powershell
   $env:SAHULAT_ADMIN_USERNAME = "your-admin-name"
   $env:SAHULAT_ADMIN_PASSWORD = "choose-a-strong-demo-password"
   ```

   In Windows **Command Prompt (CMD)**, use:

   ```cmd
   set SAHULAT_ADMIN_USERNAME=your-admin-name
   set SAHULAT_ADMIN_PASSWORD=choose-a-strong-demo-password
   ```

4. Start the application:

   ```powershell
   streamlit run app.py
   ```

Set the variables before starting Streamlit, in the same terminal window. If Streamlit is already running, stop it with `Ctrl+C`, set the variables, then start it again. For local prototypes, keep credentials private and never commit them.

## Customer portal

Choose **Customer portal** to register with a name, email, contact number, and password, or log in with an existing account. Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes. Pick a service, describe the job, and submit a request to receive a unique booking ID. Your booking history is filtered by your authenticated customer ID. Pending and Confirmed requests can be cancelled; the cancellation fee is PKR 0.

## Admin portal

Choose **Admin portal** and sign in using the configured environment credentials. The dashboard reads bookings from the CSV file and calculates total, Pending, Completed, and Cancelled counts from those records. Search by booking ID or customer name, filter by status, review request details, and update a booking status.

## CSV storage

`data/customers.csv` and `data/bookings.csv` are created automatically if missing. The application writes changes through temporary files and atomically replaces the CSV, preserving existing records and avoiding duplicate booking IDs. Treat these local files as prototype storage, not a production database. Do not enter real customer information into a public demo.

## Estimates and limitations

All service price ranges are illustrative estimates in PKR, not official Sahulat prices, quotes, or provider commitments. Actual cost can vary by location, parts, and work scope. The prototype does not dispatch technicians, accept payments, verify service providers, send notifications, or confirm appointments. It is intended for synthetic hackathon/demo records. Local CSV files have no multi-user locking or production-grade access controls.

## Development

The project was developed with **OpenCode** as the AI coding assistant. Compile-check the Python modules with:

```powershell
python -m compileall .
```
