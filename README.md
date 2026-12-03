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
- PostgreSQL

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

3. Set a PostgreSQL connection string. Do not commit database credentials.

   ```powershell
   $env:DATABASE_URL = "postgresql+psycopg://<user>:<password>@localhost:5432/gym_db"
   ```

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

Use the `DATABASE_URL` environment variable for local credentials. Before publishing this project, remove the hard-coded database password from `app/config.py` and rotate that password if it is real or has been shared.
