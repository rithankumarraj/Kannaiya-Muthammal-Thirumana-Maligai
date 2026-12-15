# Kannaiya Muthammal Thirumana Maligai — Django Admin Calendar

A Django project with a blank home page (`/`) and an Apple Calendar-inspired minimalist admin calendar (`/admin/calendar/`) where admins can mark events, edit details, and upload/manage event photos.

## Setup & Run (Windows PowerShell)

1. Make sure **Python 3.10+** is installed (download from https://www.python.org/downloads/ and check **"Add Python to PATH"**).
2. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Apply database migrations and create an admin account:
   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```
5. Start the development server:
   ```powershell
   python manage.py runserver
   ```

## URLs

- `/` — Blank home page
- `/admin/` — Django Admin (includes an **Open Calendar →** card at the top)
- `/admin/calendar/` — Minimalist Apple Calendar-style event & photo manager (admin login required)
