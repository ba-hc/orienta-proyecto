# Imagen de producción de Orienta (ENG-01). Sin secretos: todo llega por entorno o *_FILE.
FROM python:3.13-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_ENV=prod \
    DJANGO_STATIC_ROOT=/app/staticfiles \
    ORIENTA_RUNTIME_DIR=/app/.runtime \
    ORIENTA_TOMBSTONE_LOG=/var/lib/orienta/supresiones.jsonl \
    ORIENTA_BACKUP_DIR=/var/lib/orienta/respaldos

WORKDIR /app
RUN groupadd --system --gid 10001 orienta \
    && useradd --system --uid 10001 --gid orienta --home-dir /app --no-create-home orienta

# Cliente PostgreSQL 17 (Debian trixie) para respaldos. pg_dump/pg_restore deben tener la
# misma versión mayor que el servidor: compose y CI usan postgres:17.
RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY manage.py ./
COPY orienta ./orienta
COPY templates ./templates
COPY static ./static
COPY data/catalogo_udec_2027.json data/atributos_verificados.json data/extracto_aranceles_udec_2026.txt data/extracto_duraciones_udec_2026.txt data/instrumento_mini_ip_es_v1.json ./data/
COPY herramientas/importar_catalogo.py herramientas/enriquecer_catalogo.py herramientas/healthcheck.py ./herramientas/
COPY docker/entrypoint.sh /usr/local/bin/orienta-entrypoint

# collectstatic con valores ficticios de construcción: no se conectan a ninguna base ni
# quedan en la imagen (solo existen durante este RUN).
RUN DJANGO_SECRET_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(64))')" \
    ORIENTA_PAYLOAD_KEY="$(python -c 'import base64,secrets;print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())')" \
    DATABASE_URL="postgres://build:build@127.0.0.1:5432/build" \
    DJANGO_ALLOWED_HOSTS="build.invalid" \
    python manage.py collectstatic --noinput --verbosity 0 \
    && chmod 0755 /usr/local/bin/orienta-entrypoint \
    && mkdir -p /app/.runtime /var/lib/orienta \
    && chown orienta:orienta /app/.runtime /var/lib/orienta

USER orienta
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "herramientas/healthcheck.py"]
ENTRYPOINT ["orienta-entrypoint"]
CMD ["web"]
