#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
# create the login once; skipped if it already exists
if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then
  if python manage.py shell -c "import os,sys; from django.contrib.auth.models import User; sys.exit(User.objects.filter(username=os.environ['DJANGO_SUPERUSER_USERNAME']).exists())"; then
    python manage.py createsuperuser --noinput
  fi
fi
