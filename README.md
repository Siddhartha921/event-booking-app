# Event Booking System

A full-stack app where users create events and book seats. Each event has a seat limit, and the server refuses any booking that would go over it. Users can cancel their bookings, and only the organizer of an event can change it.

## Features

- Login with JWT tokens, and each user sees only their own bookings
- Create events with a date, location, and seat count
- Book seats, with a limit per event and one active booking per user per event
- Cancel a booking, which frees the seats for others
- Organizers can edit or delete their own events, and can't reduce the seat count below what's already booked

## Tech stack

- **Backend:** Django, Django REST Framework, Simple JWT, drf-spectacular (API docs)
- **Frontend:** React (Vite), React Router, Axios
- **Database:** PostgreSQL

## Project structure

```
event-booking-app/
├── config/          # Django settings and main URL routes
├── events/          # Models, serializers, views, URLs, and tests
├── frontend/        # React app (Vite)
├── requirements.txt # Python packages
└── manage.py
```

## Setup

### 1. Database

Make sure PostgreSQL is running, then create the database:

```powershell
psql -U postgres -h localhost -p 5432 -c "CREATE DATABASE event_booking;"
```

### 2. Backend

From the project root, in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a file named `.env` in the project root with these settings. Use your own values:

```
DJANGO_SECRET_KEY=your-own-long-random-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DB_PASSWORD=your-postgres-password
FRONTEND_URL=http://localhost:5173
```

Generate a secret key with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Apply the database migrations, create a login, and start the server:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### 3. Frontend

In a second PowerShell window:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173/` and log in.

## Running the tests

```powershell
python manage.py test events
```

## API

The API lives under `/api/`. Interactive documentation is at `http://127.0.0.1:8000/api/docs/` while the server is running.

| Endpoint | Purpose |
| --- | --- |
| `POST /api/token/` | Log in and get access and refresh tokens |
| `POST /api/token/refresh/` | Get a new access token |
| `/api/events/` | List and create events |
| `/api/events/<id>/` | View, edit, or delete an event (edit and delete: organizer only) |
| `/api/bookings/` | List your bookings and book seats |
| `/api/bookings/<id>/cancel/` | Cancel one of your bookings |

## Notes

- Never commit the `.env` file. It's listed in `.gitignore`.
- Access tokens expire after 30 minutes. The frontend renews them automatically with the refresh token.
- The frontend doesn't have an edit form for events yet. Organizers can edit events through the API.