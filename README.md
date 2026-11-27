# SmartOffice Pro 2.0 — Workspace Allocation System

A Flask + SQL + MongoDB + JavaScript workspace management application.

## What's included
- Existing SmartOffice login, role-based navigation, dashboard, booking flow, booking history, resources, floor map, employees, reports and SQL query lab.
- SQL (SQLite) remains the source of truth for employees, workspaces, bookings, constraints and transactions.
- MongoDB stores flexible activity events, notifications and audit history.
- MongoDB Activity Center at `/mongo-center` for Admin and Facility Manager roles.
- JavaScript page search and notification dropdown.
- MongoDB indexes are created automatically when the app first connects.

## Requirements
- Python 3.10+
- MongoDB Atlas account (or local MongoDB)
- MongoDB Compass is optional and can be used to inspect the Atlas database.

## Run on Windows PowerShell
Open a terminal inside `smart-office-system`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
py app.py
```

If the `py` command is unavailable, install Python from python.org and enable **Add Python to PATH**, then reopen VS Code.

Open http://127.0.0.1:5000

## Demo accounts (fresh SQL database)
- Admin: `admin@smartoffice.local` / `Admin@123`
- Facility Manager: `facility@smartoffice.local` / `Facility@123`
- Employee: `aarav@smartoffice.local` / `Employee@123`

Change demo passwords before using this outside a classroom demo.

## Connect MongoDB Atlas / Compass
1. In MongoDB Atlas, create a free cluster and a database user.
2. In Network Access, allow the IP address from which your app runs. For a Render-hosted app, use an appropriate Atlas network access rule; avoid leaving broad access enabled longer than necessary.
3. Copy the Atlas application connection string. URL-encode special characters in the database user's password.
4. In `.env`, set:
   - `MONGO_URI` = your Atlas connection string
   - `MONGO_DB` = `smartoffice_logs`
5. Restart Flask, sign in, and perform actions such as login or booking.
6. In MongoDB Compass, connect using the same URI. You should see database `smartoffice_logs` and collections:
   - `activity_logs`
   - `notifications`
   - `audit_history`
   - `booking_analytics` (index is prepared; future analytics events can be stored here)

MongoDB is optional: if `MONGO_URI` is not set or MongoDB is unreachable, core SQL features continue to work. The MongoDB Activity Center shows the connection state.

## Render deployment
For a Render Web Service:
- Root Directory: `smart-office-system`
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4`
- Add environment variables:
  - `SECRET_KEY`: generate a new long random value in Render
  - `MONGO_URI`: your MongoDB Atlas connection string (mark it secret)
  - `MONGO_DB`: `smartoffice_logs`
  - `DATABASE_PATH`: only set `/var/data/smart_office.db` if you have attached a persistent disk mounted at `/var/data`

The app initializes the SQL schema on import, so Gunicorn deployments also initialize the database. If you need SQL data to survive Render restarts/redeploys, attach a persistent disk or move the relational database to managed PostgreSQL. Do not commit `.env`, passwords, Atlas URIs or production secrets to GitHub.

## Database design
- SQLite relational tables: employee, office, floor, zone, desk, room, amenity, resource_amenity, booking, cancellation, access_log.
- MongoDB collections: activity_logs, notifications, audit_history, booking_analytics.
- SQL handles relationships and booking conflict prevention; MongoDB handles flexible event and notification documents.

## Project structure
```text
smart-office-system/
├── app.py
├── mongodb_extension.py
├── schema.sql
├── requirements.txt
├── .env.example
├── render.yaml
├── templates/
├── static/
│   ├── style.css
│   └── app.js
└── tests/
```
