# MysteryBox — Django Mystery Puzzle Community

A server-rendered Django application where members publish fictional mysteries, reveal clues, submit theories, and discuss cases.

## Features
- Registration, login and logout using Django authentication
- Browse, search and filter published mystery cases
- Create mystery cases with clues and a solution answer
- Reveal clues one at a time
- Submit an answer and explanation; answers are checked against the creator's solution
- Comment on cases and view community theories
- Creator dashboard for managing your cases
- Django admin
- Responsive interface using Django templates, CSS and a small amount of JavaScript
- SQLite by default; can be switched to PostgreSQL through environment variables

## Requirements
- Python 3.10+
- pip

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```
Open http://127.0.0.1:8000/

If PowerShell blocks activation, run:
```powershell
.venv\Scripts\activate.bat
```
from Command Prompt instead.

## Setup (macOS / Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Optional sample cases
```bash
python manage.py seed_cases
```
The command creates sample fictional cases. It is safe to run more than once.

## PostgreSQL (optional)
Install a PostgreSQL driver:
```bash
pip install "psycopg[binary]"
```
Set these environment variables before starting Django:
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST` (default: localhost)
- `DB_PORT` (default: 5432)

If `DB_NAME` is not set, SQLite is used.

## Project structure
```text
MysteryBox/
├── manage.py
├── requirements.txt
├── config/
├── cases/
│   ├── management/commands/seed_cases.py
│   ├── migrations/
│   ├── templates/cases/
│   ├── static/cases/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   └── urls.py
└── templates/
```

## Important notes before public deployment
This is a learning-ready project, not a production-audited service. Before deployment:
- Set a strong `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=0`.
- Set `DJANGO_ALLOWED_HOSTS` to your real domain.
- Use HTTPS and secure cookies.
- Configure email-based password reset.
- Use managed PostgreSQL and persistent media storage.
- Add rate limiting / spam protection for submissions and comments.
- Review moderation, privacy and backup policies.
- Never use real people's private information in fictional mystery cases.

## Main routes
- `/` — home and case discovery
- `/accounts/register/` — create an account
- `/accounts/login/` — login
- `/cases/create/` — publish a case (login required)
- `/my-cases/` — your published cases
- `/cases/<id>/` — case detail, clues, theories and comments
- `/admin/` — Django administration
