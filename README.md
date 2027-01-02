# TrainAI

A private log for training, weight, sleep and meals, with calorie targets that change only when you say so.

I didn't want an app that quietly moves your calorie goal. Here the server calculates a suggestion, you see it as a proposal, and it becomes the active target after you approve it. If your weight or goal changed in between, the old proposal is rejected and you make a new one. Earlier targets stay in the history.

## What works

- Profile, weight goal, training and food preferences
- Daily logs for weight, sleep, workouts and meals, each editable by date
- Weekly reviews that show missing days as missing and don't fill them in
- Calorie preview, proposal, approval and target history

Workout and meal plans are not generated yet. Exercises and foods come from a small catalog with sources, and the app refuses to pick food automatically while allergen data is incomplete.

## A few choices

- Dates follow the user's own time zone, so a late evening workout lands on the right day.
- All sets of a workout are saved in one transaction.
- Every query is limited to the signed-in owner. Passwords are hashed with Argon2id, and sessions live on the server.

## Running it

Python 3.12 and PostgreSQL.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt -c constraints.txt
cp .env.example .env                     # set DATABASE_URL
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m backend              # http://127.0.0.1:8000
```

To try it without touching your own database, `scripts/test_postgres.py --serve` starts a temporary PostgreSQL and the app on port 8001, and removes the data when you stop it. Without `--serve`, the same script runs the full test suite.

FastAPI, SQLAlchemy, Alembic, PostgreSQL, Jinja2. [Database diagram](docs/trainai-postgresql-er.svg) · [Architecture](docs/architecture.md) · [Security](docs/security.md) · [Notes](docs/NOTES.md)
