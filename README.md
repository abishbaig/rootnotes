# RootNotes

RootNotes is a full-stack notes application with a React frontend and a FastAPI backend. Users can register, log in, manage active sessions, and create, search, update, and delete their own notes.

## Overview

The project is divided into two independent applications:

- `frontend/frontend` - React 19 single-page application built with Vite and Tailwind CSS
- `backend` - FastAPI REST API using SQLAlchemy, SQLite, Redis, and JWT authentication

The frontend stores the short-lived access token in `localStorage` and receives the refresh token as an HTTP-only cookie. Axios adds the bearer token to API requests and automatically attempts refresh-and-retry when an access token expires.

## Features

- User registration and login
- Protected routes and authenticated API requests
- JWT access tokens with refresh-token rotation
- Redis-backed session tracking
- Refresh-token reuse detection
- Create, edit, delete, and search notes
- Delete-confirmation dialog
- Loading and server-error handling
- Swagger and ReDoc API documentation
- CORS configuration for local frontend origins

## Architecture

```text
Browser
  |
  | React / Axios
  v
Frontend (Vite) :5173
  |
  | HTTP + Bearer token
  | HTTP-only refresh cookie
  v
FastAPI Backend :8000
  |
  +--> SQLite / rootnotes.db
  |
  +--> Redis :6379
       |-- Refresh/session state
       `-- Redis Insight :5540
```

## Technology Stack

### Frontend

- React 19
- React Router
- Axios
- Vite 8
- Tailwind CSS
- ESLint
- React Compiler

### Backend

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- SQLite
- Pydantic
- Alembic
- Redis
- PyJWT
- `pwdlib`

## Project Structure

```text
Notes Application/
├── frontend/
│   └── frontend/
│       ├── public/
│       ├── src/
│       │   ├── components/
│       │   ├── contexts/
│       │   ├── hooks/
│       │   ├── pages/
│       │   ├── services/
│       │   ├── utils/
│       │   ├── App.jsx
│       │   ├── main.jsx
│       │   └── index.css
│       ├── .env.development
│       └── package.json
├── backend/
│   ├── app/
│   ├── core/
│   ├── models/
│   ├── routes/
│   ├── schemas/
│   ├── services/
│   ├── alembic/
│   ├── docker-compose.yml
│   ├── .env
│   └── README.md
└── README.md
```

## Prerequisites

- Node.js 20 or newer
- npm
- Python 3.11 or newer
- Docker Desktop
- Windows PowerShell for the commands below

## Quick Start

Open separate terminals for the Redis service, backend, and frontend.

### 1. Start Redis

```powershell
cd "backend"
docker compose up -d redis redis-insight
```

Redis runs on `localhost:6379`, and Redis Insight runs on `http://localhost:5540`.

### 2. Configure the Backend

Change into the backend directory and create or update `.env`:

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

Keep `.env` private and never commit a real JWT secret.

### 3. Install and Start the Backend

```powershell
cd "backend"

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install fastapi "uvicorn[standard]" sqlalchemy alembic pydantic pydantic-settings python-dotenv pwdlib pyjwt redis user-agents email-validator

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

If no Alembic migration is present, initialize a schema from the backend models:

```powershell
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

The backend is available at `http://localhost:8000`.

API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

### 4. Install and Start the Frontend

The Vite project is inside `frontend/frontend`.

```powershell
cd "frontend\frontend"
npm install
npm run dev
```

Open `http://localhost:5173`.

The development environment variable is:

```dotenv
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Update it if the backend runs on another host or port.

## API and Authentication

The backend API is mounted at `/api/v1`.

| Area | Routes |
|---|---|
| Authentication | `/api/v1/auth/register`, `/api/v1/auth/login`, `/api/v1/auth/refresh`, `/api/v1/auth/logout`, `/api/v1/auth/me`, `/api/v1/auth/sessions` |
| Notes | `/api/v1/notes/`, `/api/v1/notes/{note_id}` |

Authentication flow:

1. The user registers or logs in.
2. The backend returns an access token.
3. The frontend stores the access token in `localStorage`.
4. Axios sends `Authorization: Bearer <access_token>` on protected requests.
5. The refresh token is stored as an HTTP-only cookie.
6. A `401` response triggers `/auth/refresh`, then the original request is retried.
7. If refresh fails, the access token is cleared and the browser is redirected to `/login`.

## Frontend Features

- `/login` - User login
- `/register` - Account registration
- `/` - Protected notes dashboard
- Search filtering across note titles and content
- Create and edit note form
- Delete confirmation modal
- Loading feedback and server-unavailable timeout handling
- Automatic logout on invalid or expired authentication

## Main Frontend Files

| Path | Responsibility |
|---|---|
| `src/App.jsx` | Application routes |
| `src/contexts/AuthContext.jsx` | Authentication state and actions |
| `src/hooks/useNote.js` | Note state and CRUD operations |
| `src/services/api.js` | Shared Axios clients |
| `src/services/auth.js` | Authentication API calls and token refresh interceptor |
| `src/services/note_crud_opts.js` | Note API calls |
| `src/components/ProtectedRoute.jsx` | Redirect unauthenticated users |
| `src/pages/Home.jsx` | Main notes dashboard |

## Available Scripts

Run these from `frontend/frontend`:

| Command | Purpose |
|---|---|
| `npm run dev` | Start the Vite development server |
| `npm run build` | Create a production build |
| `npm run preview` | Preview the production build |
| `npm run lint` | Run ESLint |

## Backend Reference

Backend-specific setup, environment variables, migrations, endpoint details, and project structure are documented in [backend/README.md](backend/README.md).

## Development Notes

- Run the backend on port `8000` and the frontend on port `5173` for the default CORS and API configuration.
- Redis must be running for login, refresh, logout, and active-session features.
- The default SQLite database is `backend/rootnotes.db`.
- Browser refresh cookies require `withCredentials: true`, which is configured in the frontend Axios clients.
- Use `SECURE_COOKIES=True` only when the application is served over HTTPS.

## Troubleshooting

### Frontend cannot reach the backend

- Confirm `VITE_API_BASE_URL=http://localhost:8000/api/v1`.
- Confirm FastAPI is running on port `8000`.
- Confirm `http://localhost:5173` is included in the backend `ALLOWED_ORIGINS`.

### Redis connection fails

```powershell
cd "backend"
docker compose up -d redis
docker compose ps
```

The Redis container should listen on port `6379`.

### CORS or refresh-cookie errors

- Keep the frontend origin exactly aligned with `ALLOWED_ORIGINS`.
- Confirm `withCredentials: true` is enabled in the Axios clients.
- In local HTTP development, use `SECURE_COOKIES=False`.
- In HTTPS production, use `SECURE_COOKIES=True`.

### Database migration issues

Run Alembic commands from `backend`, where `alembic.ini` is located:

```powershell
cd "backend"
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```