# TraceCycleAI Warmup

This repository contains a Flask task-list application backed by PostgreSQL.

## Run locally

Use Python 3.10 or later. Install the dependencies:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set `SECRET_KEY` to a long random value and `DATABASE_URL` to a PostgreSQL
connection URL. For local development, these can be placed in a `.env` file
(it is ignored by Git). Then start the app:

```sh
flask --app app run
```

The app creates its database tables during startup. The database must be
reachable and the configured database user must be allowed to create tables.

## Routes

- `GET /` and `GET /login` show the login / sign-up form; `POST` to either
  submits it.
- `POST /logout` signs out the current user.
- `GET /dashboard` shows the signed-in user's lists.
- `POST /lists/create`, `/lists/<id>/rename`, and `/lists/<id>/delete`
  create, rename, and delete lists.
- `POST /lists/<id>/items/add` adds an item. `POST /items/<id>/edit`,
  `/items/<id>/toggle`, and `/items/<id>/delete` update or remove items.
- `GET /page/<slug>` displays one of the informational pages.
- `GET /health` checks that the database is reachable.

List routes require authentication. The login page is available at the site
root (`/`), so opening `http://localhost:5000/` starts at the right screen.

## Deploy to Render

1. In Render, create a **PostgreSQL** database and a **Web Service** connected
   to this GitHub repository. Put both in the same region.
2. Set the web service's build command to `pip install -r requirements.txt`
   and its start command to `gunicorn app:app`.
3. Add these environment variables to the web service:
   - `DATABASE_URL`: the database's **internal** connection URL from Render.
   - `SECRET_KEY`: a long, random secret generated for this app. Keep it private.
   - `APP_ENV`: `production`.
4. Set the service's health-check path to `/health`.

The app connects to PostgreSQL and creates its tables when Gunicorn imports
`app.py`, so `DATABASE_URL` must be present and the database available before
the service starts. Do not commit `.env` or production secrets to the repo.
