# ClaimKeep — Personal Purchase, Receipt, and Warranty Tracker

A Django + Supabase (PostgreSQL) web application for tracking personal purchases, storing digital receipts, and monitoring warranty expiration statuses.

## Features
- **Role-Based Access Control:** Separate dashboards and permissions for **Admin** and **Consumer** accounts.
- **Category Management (CRUD):** Admins manage global default categories; Consumers can create, edit, and delete their own custom categories.
- **Purchase & Warranty Tracking (CRUD):** Log purchases with store details, price, purchase date, warranty expiry date, notes, and digital receipt uploads.
- **Live Warranty Status & Filtering:** Automatic status badges (`Active`, `Expiring Soon`, `Expired`, `No Warranty`) with search and filter controls.

## Tech Stack
- **Backend:** Django (Python)
- **Database:** Supabase (PostgreSQL)
- **Frontend:** Django Templates + Tailwind CSS
- **Version Control:** Git / GitHub (Feature Branch Workflow)

## Local Setup
1. Clone the repository and activate the virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt

## Running Automated Tests

Activate the virtual environment and run the Django test suite:

```powershell
python manage.py test   