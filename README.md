# Marketing Content API

A Flask API that helps entrepreneurs and small businesses create, review, and improve captions and hooks for their social media.

## Quick Start with Docker Compose (recommended)

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/) (includes Docker Compose).

1. Clone the repository and enter it:

```
git clone https://github.com/jennygeska-oss/marketingcontent.git
cd marketingcontent
```

2. Create your environment file from the example:

```
cp .env.example .env
```

Then open `.env` and replace both `change-me` values with long random strings (see "Environment Variables" below for a one-line generator). Leave `DATABASE_URL` blank; Docker Compose sets it for you.

3. Build and start the API and its PostgreSQL database:

```
docker compose up --build
```

On startup the container runs `flask db upgrade` to create the tables, then serves the API with Gunicorn on port 8000.

4. In a second terminal, check that it's running:

```
curl http://localhost:8000/health
```

Expected: `{"database":"ok","status":"ok"}` with status 200.

5. Optional: run the redacted test scripts against the container:

```
BASE=http://localhost:8000 sh check_auth.sh
BASE=http://localhost:8000 sh check_captions.sh
```

To stop: press `Ctrl+C`, then `docker compose down`. Add `-v` (`docker compose down -v`) to also delete the database data.

The database password in `docker-compose.yml` is a local-development placeholder. Set `POSTGRES_PASSWORD` in `.env` to override it; never use the placeholder in a real deployment.

## Local Setup without Docker

1. Create and activate a virtual environment:

```
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```
pip install -r requirements.txt
```

3. Create your local environment file, then replace the placeholder values (never commit .env):

```
cp .env.example .env
```

4. Create the database tables:

```
FLASK_APP="app:create_app('development')" flask db upgrade
```

5. Check that the app starts:

```
FLASK_APP="app:create_app('development')" flask routes
```

## Environment Variables

The app reads its settings from a `.env` file. `.env.example` lists every variable with a safe placeholder. Copy it to `.env` and fill in your own values. `.env` is listed in `.gitignore` so real secrets never get committed.

| Variable | What it does | Notes |
|---|---|---|
| `SECRET_KEY` | Flask's secret key, used to sign sessions and other secure data | Replace `change-me` with a long random string |
| `DATABASE_URL` | Connection string for the database | Blank in the example; set it to your database location, such as a local SQLite file |
| `APP_NAME` | Display name for the app | Set to `Captions API` by default |
| `JWT_SECRET_KEY` | Key used to sign JSON Web Tokens for authentication | Replace `change-me` with a different long random string than `SECRET_KEY` |

To generate a random key:

```
python3 -c "import secrets; print(secrets.token_hex(32))"
```

## Database Migrations

**Current status:** No database models exist yet, so no migrations have been created or run. The database schema is still empty.

**Planned workflow:** Once the first model (the captions/hooks resource) is added, I'll install Flask-Migrate and handle migrations with these commands:

```
# One time only: set up the migrations folder
flask db init

# After adding or changing a model: generate a migration
flask db migrate -m "describe the change"

# Apply the migration to the database
flask db upgrade
```

Each generated migration file should be reviewed before running `upgrade`, then committed to Git so everyone's database stays in sync.
## API Endpoints

All `/captions` routes require `Authorization: Bearer <token>` (get a token from `/auth/login`). Missing or invalid token → `401 {"error": "Missing or invalid token"}`.

| Method | Route | Success |
|---|---|---|
| POST | `/auth/register` | `201 {"id", "email"}` |
| POST | `/auth/login` | `200 {"access_token", "token_type"}`; bad email or password → `401 {"error": "Invalid email or password"}` |
| POST | `/captions` | `201` caption (needs `hook`, `caption_text`; optional `platform`) |
| GET | `/captions` | `200` list of *your* captions |
| GET | `/captions/<id>` | `200` caption |
| PATCH | `/captions/<id>` | `200` updated caption |
| DELETE | `/captions/<id>` | `204` no content |

### Ownership rule ("not yours" response)

Users can only read, edit or delete their own captions. If a caption belongs to another user, the API returns **`404 {"error": "Caption not found"}`**, the same response as a caption that doesn't exist. This hides which caption IDs exist. The owner is always taken from the token, never from the request body.

To test locally (app running on port 5001): `sh check_auth.sh` and `sh check_captions.sh`. Both scripts redact tokens and never print passwords.
