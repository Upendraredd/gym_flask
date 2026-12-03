# UPPI Gym API

A REST API for managing gym users, trainer assignments, and workout check-ins. It is built with Flask, SQLAlchemy, PostgreSQL, and Swagger UI.

## Features

- Register student and trainer accounts
- Assign a trainer to a student
- Start and end workout sessions
- Track per-session and cumulative workout duration
- List registered members, today's check-ins, and active sessions
- Browse interactive API documentation at `/docs`

## Requirements

- Python 3.10 or later
- PostgreSQL (optional; SQLite is used by default for local development)

## Setup

1. Create and activate a virtual environment.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the dependencies.

   ```powershell
   pip install -r requirements.txt
   ```

3. Optional: connect to PostgreSQL. Without this setting, the app uses a local SQLite database (`gym.db`). Do not commit database credentials.

   ```powershell
   $env:POSTGRES_PASSWORD = "<your-password>"
   # Optional values when different from the defaults:
   # $env:POSTGRES_USER = "postgres"
   # $env:POSTGRES_HOST = "localhost"
   # $env:POSTGRES_PORT = "5432"
   # $env:POSTGRES_DB = "gym_db"
   ```

   Alternatively, set one complete `DATABASE_URL` value. Passwords are read only from environment variables and are never committed.

4. Create the tables and add the sample trainer and student.

   ```powershell
   python seed.py
   ```

5. Start the development server.

   ```powershell
   python run.py
   ```

The API is available at `http://127.0.0.1:5000`, and Swagger UI is available at `http://127.0.0.1:5000/docs`.

## API endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | API status and documentation link |
| `GET` | `/registered-members` | List registered users |
| `POST` | `/register` | Register a student or trainer |
| `POST` | `/enroll` | Assign a trainer to a student |
| `POST` | `/login` | Start a workout session |
| `POST` | `/logout` | End a workout session |
| `GET` | `/today-logins` | List users who checked in today |
| `GET` | `/currently-login` | List users with an open workout session |

### Example: register a student

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/register `
  -ContentType "application/json" `
  -Body '{"username":"student2","password":"change-this-password","role":"student"}'
```

### Example: start a workout session

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/login `
  -ContentType "application/json" `
  -Body '{"username":"student2","password":"change-this-password"}'
```

## Tests

Run the test suite with:

```powershell
pytest
```

## Security note

Use `POSTGRES_PASSWORD` or `DATABASE_URL` for local credentials. Never put a real password in `app/config.py`, `.env.example`, or a Git commit.

## Route and Tips

After cloning the repository on another computer, create a virtual environment and install the dependencies:

```powershell
git clone https://github.com/Upendraredd/gym_flask.git
cd gym_flask
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

To use an existing PostgreSQL database, set the password in the current terminal before starting the app:

```powershell
$env:POSTGRES_PASSWORD = "<your-postgres-password>"
python seed.py
python run.py
```

To use the local SQLite database instead, do not set `POSTGRES_PASSWORD` or `DATABASE_URL`. Run `python seed.py` once, then start the server with `python run.py`.

Useful routes:

| URL | Purpose |
| --- | --- |
| `http://127.0.0.1:5000/` | API status |
| `http://127.0.0.1:5000/docs` | Interactive Swagger documentation |
| `http://127.0.0.1:5000/registered-members` | Registered member list |
