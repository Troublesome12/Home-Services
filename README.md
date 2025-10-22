# Privacy-by-Design Home Services (Django)

A secure “Home Services” demo app for **COMP SCI 7412/4812 – Secure Software Engineering**.  
It demonstrates **privacy-by-design**: minimal data collection, TOTP 2FA, secure cookies, brute‑force protection (django‑axes), CSRF, and IDOR protections.

---

## 1. Install the Environment

### Prerequisites
- Python **3.11+** (works on 3.12/3.14)
- `pip` and `venv`
- (Optional) PostgreSQL 14+ (SQLite used by default)

### Clone & Create Virtualenv
```bash
git clone <YOUR-REPO-URL> home-services
cd home-services

python -m venv venv
# macOS / Linux
source venv/bin/activate
# Windows PowerShell
# .\venv\Scripts\Activate.ps1
```

### Install Dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> If a migration hook tries to run `black` and you don't have it, either install it (`pip install black`) or disable that hook.

### Configure Environment
Create a **.env** in the project root (values for development; change for production):
```env
DEBUG=True
SECRET_KEY=change-me
ALLOWED_HOSTS=127.0.0.1,localhost

# SQLite by default (no DB URL needed)
# To use Postgres, uncomment and edit:
# DATABASE_URL=postgres://user:pass@127.0.0.1:5432/homeservices

# Cookies (turn these True in production w/ HTTPS)
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False

# Axes (brute-force protection)
AXES_ENABLED=True
AXES_COOLOFF_TIME=1  # hours
```

### Database Migrations & Superuser
```bash
python manage.py migrate
python manage.py createsuperuser
```

### Run the Dev Server
```bash
python manage.py runserver
```
Open: **http://127.0.0.1:8000**

---

## 2. Commands

```bash
# Start server
python manage.py runserver

# Make & apply migrations
python manage.py makemigrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Collect static (production)
python manage.py collectstatic

# Check for issues
python manage.py check

# Freeze requirements
pip freeze > requirements.txt
```

### django-axes Utilities (brute-force defense)
```bash
# Reset ALL lockouts (useful during dev)
python manage.py axes_reset

# Reset a single user
python manage.py axes_reset_username <username>

# Reset by IP
python manage.py axes_reset_ip 127.0.0.1
```
---

## 3. Two‑Factor Authentication (TOTP)

**Enable**
1. Log in → **Profile** (`/profile/`).
2. In the 2FA card, scan the QR or copy the secret into your authenticator app.
3. Enter the 6‑digit code → **Verify & Enable**.

**Login flow with 2FA**
- Enter username/password and submit.
- If required, an **OTP modal** opens → enter code → sign in.

---

## 4. Troubleshooting

- **405 on /logout**: Ensure you submit a **POST** form to `users:logout` and use Django’s `LogoutView`.
- **TemplateDoesNotExist: users/locked_out.html**: Add `templates/users/locked_out.html` or set `AXES_LOCKOUT_URL` to a custom view.
- **Axes username callable error**: If you override `AXES_USERNAME_CALLABLE`, it must accept `(request, credentials)`; otherwise remove it.
- **OTP modal doesn’t appear**: Ensure Bootstrap bundle is loaded (without `defer`) or the inline script waits for `window.bootstrap`.
- **Black not found**: `pip install black` or disable the migration formatter hook.

---

## 5. Project Layout (selected)

```
core/         – settings, urls, base views/templates
users/        – Login/Register, custom 2FA login form (modal flow)
profiles/     – UserProfile, profile detail + embedded 2FA panel
catalog/      – Services & Packages list/detail
bookings/     – Booking models, list/detail, status transitions
payments/     – (stub) payment examples
templates/    – base.html and app templates
static/       – favicon & assets
```
