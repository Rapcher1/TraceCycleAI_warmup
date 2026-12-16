# Task List App

A small multi-user web app for keeping private to-do lists. Each user signs up, creates lists, adds items to them, ticks items off as done, and sees how many items are still open in each list.

## Live demo

- **Live URL (HTTPS):** `<PASTE LIVE URL HERE>`
- **Repository:** https://github.com/Rapcher1/TraceCycleAI_warmup

### Judge test account

| Field    | Value                |
|----------|----------------------|
| Email    | `judge@example.com`  |
| Password | `JudgePass123!`      |

The account already has a list containing both open and completed items.

> The app is on a free hosting tier. If nobody has visited for a while, the first page load can take 30-60 seconds while the server wakes up. Please wait for it; later pages are fast.

---

## What was built

- **Accounts:** sign up, log in and log out with email and password. Passwords are hashed, never stored in plain text. Sessions persist across page reloads.
- **Clear error messages** for empty fields, invalid email format, a too-short password, a wrong password, and an email that is already registered.
- **Lists:** create, rename and delete (with a confirmation prompt).
- **Items:** add, edit text, mark done / not done, and delete.
- **Open counter:** each list shows how many of its items are still open.
- **Done items** are struck through and sorted below open items.
- **Privacy:** every list and item route checks on the server that the record belongs to the logged-in user. Changing an ID in the URL returns a 404 and changes nothing.
- **Responsive layout** that works on phones and desktops.
- **Persistent storage:** data lives in a hosted PostgreSQL database, so it survives server restarts and redeploys, and the same account shows the same data in any browser.

## Tech stack & hosting

| Part        | Choice |
|-------------|--------|
| Language    | Python 3 |
| Web framework | Flask (Blueprints: `auth`, `lists`) |
| Login/session | Flask-Login |
| Database    | PostgreSQL (hosted, e.g. Neon) |
| Server      | gunicorn |
| Frontend    | Server-rendered Jinja templates, plain CSS (`static/style.css`) |
| Hosting     | `<Render / Railway>` with HTTPS |
| Tests       | pytest |

### Project layout

```
app.py              App setup, SECRET_KEY, blueprint registration
db.py               Database connection and table creation
auth.py             Sign up, log in, log out
lists.py            List and item routes with ownership checks
templates/          base.html, login.html, dashboard.html
static/style.css    Responsive styling
tests/test_app.py   Automated tests
requirements.txt    Python dependencies
.env.example        Template for environment variables
```

### Database schema

- `users` — `id`, `email` (unique), `password_hash`
- `lists` — `id`, `user_id` → users, `title`
- `items` — `id`, `list_id` → lists, `content`, `is_done`

## How to run locally

You need Python 3.10+ and a PostgreSQL database (a free Neon database works fine).

```bash
# 1. Get the code
git clone https://github.com/Rapcher1/TraceCycleAI_warmup.git
cd TraceCycleAI_warmup

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and set:
#   SECRET_KEY=<any long random string>
#   DATABASE_URL=postgresql://user:password@host/dbname

# 5. Run the app (tables are created on first start)
flask run
# or: python app.py
```

Then open http://127.0.0.1:5000.

### Run the tests

```bash
pip install pytest
pytest tests/
```

The tests use the database in `DATABASE_URL`, so point it at a throwaway database, not the live one.

### Create the judge account

```bash
python seed_judge.py
```

This creates `judge@example.com` with a sample list. It is safe to run more than once.

## Known issues

- **Cold starts:** the free hosting tier sleeps when idle, so the first request after a quiet period is slow.
- **No CSRF tokens** on forms. Ownership checks and session login protect the data, but a production version should add CSRF protection (e.g. Flask-WTF).
- **No password reset or email verification.** A forgotten password cannot be recovered.
- **Full page reloads:** every action submits a form and reloads the dashboard, rather than updating in place.
- **No limit** on the number of lists, items or login attempts.
- `<Add anything else the team finds before submission>`

## Team

Built by a five-person team, with each member owning separate files:

| Member   | Area |
|----------|------|
| Rapcher1     | App setup, database, deployment |
| ambanigodwin | Authentication |
| Hardergwn    | Lists and items |
| Rapcher1     | Templates and styling |
| AZ259        | Tests, README, judge account, submission |

`<Replace "Person N" with real names>`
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
