FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_SETTINGS_MODULE=config.settings.prod

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# collectstatic necesita settings válidos, pero no secretos reales.
RUN SECRET_KEY=build-only-$(python -c "import secrets;print(secrets.token_hex(32))") \
    IP_HASH_SALT=build-only-salt-000 DATABASE_URL=sqlite:////tmp/build.db \
    EMAIL_HOST=x EMAIL_HOST_USER=x EMAIL_HOST_PASSWORD=x ADMIN_URL=build/ ALLOWED_HOSTS=x \
    DEFAULT_FROM_EMAIL=build@x NOTIFY_EMAIL=build@x SECURITY_CONTACT=mailto:build@x \
    python manage.py collectstatic --noinput

RUN useradd --create-home --uid 10001 app && chown -R app /app
USER app

EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]
