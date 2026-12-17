# RootNotes Backend

The RootNotes backend is a FastAPI REST API for user authentication and user-owned notes. It uses SQLAlchemy for database access, SQLite for local persistence, Redis for refresh-token session state, and JWT bearer authentication.

## Features

- User registration and login
- Password hashing with `pwdlib`
- JWT access tokens and refresh-token cookies
- Redis-backed active-session tracking
- Refresh-token reuse detection and session revocation
- Device and browser session metadata
- Per-user note creation, listing, updating, and deletion
- CORS support for the configured frontend origins
- Automatic OpenAPI documentation at `/docs`

## Technology Stack

- Python
- FastAPI and Uvicorn
- SQLAlchemy 2
- SQLite
- Pydantic and Pydantic Settings
- Alembic
- Redis
- PyJWT
- `pwdlib`
- `user-agents`
- Docker Compose

## Project Structure

```text
backend/
├── app/
│   ├── main.py          # FastAPI application and middleware
│   └── dependency.py    # Database and authentication dependencies
├── core/
│   ├── config.py        # Environment-based application settings
│   ├── database.py      # SQLAlchemy engine and session factory
│   ├── redis_client.py  # Redis connection
│   └── security.py      # Password hashing and JWT helpers
├── models/
│   ├── auth_model.py    # User model
│   ├── note_model.py    # Note model
│   └── session_model.py # SQLAlchemy session model
├── routes/
│   ├── auth_routes.py   # Authentication endpoints
│   └── note_routes.py   # Note endpoints
├── schemas/
│   ├── user_schema.py   # User request and response schemas
│   └── note_schema.py   # Note request and response schemas
├── services/
│   ├── auth_services.py # Authentication and session logic
│   └── note_services.py # Note database operations
├── alembic/
│   └── env.py           # Alembic database migration environment
├── docker-compose.yml   # Redis and Redis Insight services
└── .env                 # Local environment configuration
```

## Prerequisites

- Python 3.11 or newer
- Docker Desktop, for Redis and Redis Insight
- A frontend allowed by `ALLOWED_ORIGINS`, or an API client such as Swagger UI or Postman

## Environment Configuration

Create a `.env` file in the `backend` directory. The settings loader requires all variables below:

```dotenv
APP_NAME=RootNotes API
DATABASE_URL=sqlite:///./rootnotes.db
DEBUG=True
SECURE_COOKIES=False
ALLOWED_ORIGINS=["http://localhost:5173","http://localhost:3000","http://localhost:8000"]
SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=2
```

| Variable | Purpose |
|---|---|
| `APP_NAME` | Name shown in the FastAPI/OpenAPI application metadata |
| `DATABASE_URL` | SQLAlchemy database URL |
| `DEBUG` | Enables FastAPI debug mode |
| `SECURE_COOKIES` | Sets the `Secure` flag on the refresh-token cookie |
| `ALLOWED_ORIGINS` | JSON-style list of origins accepted by CORS |
| `SECRET_KEY` | Secret used to sign and verify JWT tokens |
| `ALGORITHM` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh-token and Redis-session lifetime setting |

Never commit `.env` or a real `SECRET_KEY`. Use `SECURE_COOKIES=True` in HTTPS deployments.

## Local Setup

The repository includes a Windows virtual environment, but create or activate a fresh virtual environment if needed.

### Windows PowerShell

```powershell
cd backend

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install fastapi "uvicorn[standard]" sqlalchemy alembic pydantic pydantic-settings python-dotenv pwdlib pyjwt redis user-agents email-validator
```

If PowerShell blocks activation, allow scripts for the current user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### Start Redis

From the `backend` directory:

```powershell
docker compose up -d redis redis-insight
```

Redis is available at `localhost:6379`. Redis Insight is available at `http://localhost:5540`.

### Start the API

From the `backend` directory:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

You can also run the module directly:

```powershell
python app\main.py
```

The API is then available at:

- API: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

## Database and Migrations

The default database is `backend/rootnotes.db`. SQLAlchemy creates an engine and session factory, while Alembic reads the database URL from the application configuration.

Because no migrations are included in the repository by default, initialize the database schema for a fresh SQLite database with Alembic:

```powershell
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

Future model changes can be tracked with:

```powershell
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

## API Overview

All API routes are mounted under `/api/v1`.

### Authentication

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| `POST` | `/api/v1/auth/register` | None | Register a user |
| `POST` | `/api/v1/auth/login` | None | Log in and receive an access token |
| `POST` | `/api/v1/auth/refresh` | Refresh cookie | Rotate refresh token and receive a new access token |
| `POST` | `/api/v1/auth/logout` | Bearer access token | Revoke the current session |
| `GET` | `/api/v1/auth/me` | Bearer access token | Return the current user |
| `GET` | `/api/v1/auth/sessions` | Bearer access token | List Redis-tracked active sessions |

### Notes

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| `POST` | `/api/v1/notes/` | Bearer access token | Create a note |
| `GET` | `/api/v1/notes/` | Bearer access token | Get notes owned by the current user |
| `PUT` | `/api/v1/notes/{note_id}` | Bearer access token | Update a user-owned note |
| `DELETE` | `/api/v1/notes/{note_id}` | Bearer access token | Delete a user-owned note |

Send authenticated note requests with:

```http
Authorization: Bearer <access_token>
```

## Authentication Flow

1. A user registers with a name, email, password, and matching password confirmation.
2. Login validates the credentials and creates an access token.
3. Login creates a session ID and refresh-token JTI, stores session metadata in Redis, and sets `refresh_token` as an HTTP-only cookie.
4. Protected note endpoints validate the bearer access token.
5. `/auth/refresh` verifies the refresh-token JTI against Redis and rotates it.
6. If a refresh token is reused after rotation, the active session is revoked and the refresh cookie is deleted.
7. `/auth/logout` removes the session state and clears the refresh cookie.

## Example Requests

### Register

```json
POST /api/v1/auth/register

{
  "name": "Jane Doe",
  "email": "jane@example.com",
  "password": "strong-password",
  "confirm_password": "strong-password"
}
```

### Login

```json
POST /api/v1/auth/login

{
  "email": "jane@example.com",
  "password": "strong-password"
}
```

The login response contains the bearer access token. The refresh token is sent only as an HTTP-only cookie.

### Create a Note

```json
POST /api/v1/notes/
Authorization: Bearer <access_token>

{
  "title": "Project ideas",
  "content": "Build and document a notes application."
}
```

## Data Models

### User

- `id`
- `name`
- `email`
- unique email address
- hashed password
- `created_at`
- `updated_at`

### Note

- `id`
- `title`
- `content`
- `user_id`
- `created_at`
- `updated_at`

Note queries are scoped to the authenticated user. The SQLAlchemy model includes a relationship between users and notes.

### Session

Redis session records use `session:<session_id>` hashes and `user:<user_id>:sessions` sets. They store:

- User ID
- Session ID
- Device, operating system, browser, and client IP metadata
- Refresh-token JTI
- Token compromise status

The implementation also declares a SQLAlchemy `Sessions` model for session persistence.

## Request Validation and Errors

- Pydantic validates registration, login payload structure, and note request bodies.
- Registration requires passwords of at least 8 characters and matching confirmation passwords.
- Validation errors return HTTP `422` with a field-to-message `errors` object.
- Invalid or expired bearer tokens return HTTP `401`.
- Missing note ownership or deletion targets return HTTP `404`.
- Redis session-state failures return HTTP `503` during login.
- Unexpected route failures are logged and returned as generic `500` responses.