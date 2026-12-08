# ClaimKeep — Personal Purchase, Receipt, and Warranty Tracker

A Django + Supabase (PostgreSQL) web application for tracking personal purchases, storing digital receipts, and monitoring warranty expiration statuses.

## Live Deployment
- **Production URL:** https://claimkeep-ibale-danielleben-g8.onrender.com
- **GitHub Repository:** https://github.com/dendennnnn/ClaimKeep-Ibale-DanielleBen-G8

## Test Accounts
| Role | Username / Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@claimkeep.com` | `AdminPass123!` |
| **Consumer** | `denibale05@gmail.com` | `Dendengwapo1-` |

## Features
- **Role-Based Access Control:** Separate dashboards and permissions for **Admin** and **Consumer** accounts.
- **Category Management (CRUD):** Admins manage global default categories; Consumers can create, edit, and delete their own custom categories.
- **Purchase & Warranty Tracking (CRUD):** Log purchases with store details, price, purchase date, warranty expiry date, notes, and digital receipt uploads.
- **Live Warranty Status & Filtering:** Automatic status badges (`Active`, `Expiring Soon`, `Expired`, `No Warranty`) with search and filter controls.

## Tech Stack
- **Backend:** Django (Python)
- **Database:** Supabase (PostgreSQL)
- **Frontend:** Django Templates + Tailwind CSS
- **Deployment:** Render (Gunicorn + WhiteNoise)
- **Version Control:** Git / GitHub (Feature Branch Workflow)

## Local Setup
1. Clone the repository and activate the virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Configure your `.env` file with your Supabase PostgreSQL credentials, run `python manage.py migrate`, and start the server with `python manage.py runserver`.

## Running Automated Tests
Activate the virtual environment and run the Django test suite:
```powershell
python manage.py test
```

## Deployment Steps (Render + Supabase)
1. Installed `gunicorn` and `whitenoise`, then froze dependencies into `requirements.txt`.
2. Updated `claimkeep_project/settings.py` for production (`DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `STATIC_ROOT`, and `WhiteNoiseMiddleware`).
3. Created `build.sh` to install dependencies, run `collectstatic --no-input`, and apply database migrations on every deploy.
4. Configured `claimkeep_project/urls.py` to serve uploaded media files when `DEBUG=False`.
5. Connected the GitHub `main` branch to a Render Free Web Service with Supabase PostgreSQL credentials, `SECRET_KEY`, and `DEBUG=False` set as environment variables.
