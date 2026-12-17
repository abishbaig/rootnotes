# RootNotes Frontend

RootNotes is a React-based notes application with registration, login, protected routes, note search, note creation, editing, and deletion. The frontend communicates with a separate REST API and supports access-token refresh.

## Features

- Register a new user with client-side password validation
- Log in and log out
- Restore the current authenticated user on page load
- Protect the home page from unauthenticated users
- Create, read, update, and delete notes
- Search notes by title or content
- Display loading, empty, validation, and API error states
- Automatically retry a request after refreshing an expired access token

## Tech Stack

- React 19
- React Router DOM 7
- Vite 8
- Axios
- Tailwind CSS 3
- PostCSS and Autoprefixer
- ESLint

## Project Structure

```text
frontend/
|-- public/
|   `-- favicon.svg
|-- src/
|   |-- components/
|   |   |-- NoteCard.jsx
|   |   |-- NoteForm.jsx
|   |   |-- NoteList.jsx
|   |   `-- ProtectedRoute.jsx
|   |-- contexts/
|   |   `-- AuthContext.jsx
|   |-- hooks/
|   |   `-- useNote.js
|   |-- pages/
|   |   |-- Home.jsx
|   |   |-- Login.jsx
|   |   `-- Register.jsx
|   |-- services/
|   |   |-- api.js
|   |   |-- auth.js
|   |   `-- note_crud_opts.js
|   |-- utils/
|   |   `-- timeout.js
|   |-- App.jsx
|   |-- index.css
|   `-- main.jsx
|-- .env.development
|-- index.html
|-- package.json
|-- postcss.config.js
|-- tailwind.config.js
`-- vite.config.js
```

## Prerequisites

- Node.js 18 or newer
- npm
- A running RootNotes backend API

## Getting Started

1. Install dependencies:

   ```bash
   npm install
   ```

2. Configure the API URL in `.env.development`:

   ```env
   VITE_API_BASE_URL=http://localhost:8000/api/v1
   ```

   For another environment, use the corresponding Vite environment file or set `VITE_API_BASE_URL` before starting the app.

3. Start the frontend development server:

   ```bash
   npm run dev
   ```

4. Open the URL printed by Vite, normally `http://localhost:5173`.

The backend must be running at the configured API base URL. Requests also use credentials because Axios is configured with `withCredentials: true`.

## Available Scripts

| Command | Description |
| --- | --- |
| `npm run dev` | Start the Vite development server |
| `npm run build` | Create a production build in `dist/` |
| `npm run preview` | Preview the production build locally |
| `npm run lint` | Run ESLint |

## Application Routes

| Route | Access | Purpose |
| --- | --- | --- |
| `/` | Protected | View, search, create, edit, and delete notes |
| `/login` | Public | Sign in |
| `/register` | Public | Create an account |

## API Contract

The frontend expects the following REST endpoints under `VITE_API_BASE_URL`.

### Authentication

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/auth/register` | Register a user |
| `POST` | `/auth/login` | Log in and return `access_token` |
| `POST` | `/auth/logout` | Invalidate the server-side session |
| `POST` | `/auth/refresh` | Return a refreshed `access_token` |
| `GET` | `/auth/me` | Return the current authenticated user |

### Notes

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/notes` | Fetch all notes |
| `POST` | `/notes` | Create a note |
| `PUT` | `/notes/:id` | Update a note |
| `DELETE` | `/notes/:id` | Delete a note |

Note objects created and rendered by this frontend use the following shape:

```json
{
  "id": "note-id",
  "title": "Note title",
  "content": "Note content"
}
```

## Authentication Behavior

- The access token is stored in `localStorage` under `access_token`.
- Axios adds `Authorization: Bearer <access_token>` to protected requests.
- Login, registration, and refresh requests are excluded from the normal Authorization and refresh behavior.
- When a protected request receives `401`, the app requests a new access token, updates `localStorage`, and retries the original request.
- If refresh fails, the access token is removed and the browser is redirected to `/login`.
- Authentication cookies are enabled with `withCredentials: true`.

## Form Validation

Registration requires:

- Name with at least 3 characters
- Matching password and confirmation fields
- Password with at least 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character

Login requires a non-empty email and password with at least 8 characters. Note submissions require both a title and content.

## Development Notes

- `src/hooks/useNote.js` owns note loading and CRUD state.
- `src/contexts/AuthContext.jsx` owns authentication state and navigation.
- `src/services/api.js` creates the shared Axios clients.
- `src/services/auth.js` adds request/response authentication interceptors.
- `src/utils/timeout.js` adds request timeout handling; note fetching currently uses a 15-second timeout.
- Tailwind scans `index.html` and all JavaScript/JSX files under `src`.
