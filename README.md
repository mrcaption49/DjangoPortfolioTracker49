# Portfolio Tracker - mrcaption49
-- 002@gmail.com

## Deploy on Render
1. Push this folder to GitHub.
2. Render > New > Postgres. Note the region.
3. Render > New > Web Service, same region, pick the repo.
   - Build command: `bash build.sh`
   - Start command: `gunicorn config.wsgi`
4. Environment variables:
   - `DATABASE_URL`: the database's Internal Database URL
   - `SECRET_KEY`: a long random value
   - `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD`: your login

The free Postgres plan expires 30 days after creation and has no backups. Use a paid plan for real data.

## Run locally (needs PostgreSQL)
    createdb portfolio
    export DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/portfolio
    # Windows PowerShell: $env:DATABASE_URL="postgresql://USER:PASSWORD@localhost:5432/portfolio"
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

App: http://127.0.0.1:8000/  Admin: http://127.0.0.1:8000/admin/
Sample data (optional, local): `python manage.py seed_data --username <your-username>`
