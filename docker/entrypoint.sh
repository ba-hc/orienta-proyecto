#!/bin/sh
# Punto de entrada de la imagen. Uso: web | worker | migrate | release | manage <args>
set -eu
case "${1:-web}" in
  web)
    exec gunicorn orienta.wsgi:application \
      --bind "0.0.0.0:${PORT:-8000}" \
      --workers "${WEB_CONCURRENCY:-3}" \
      --threads "${GUNICORN_THREADS:-4}" \
      --timeout "${GUNICORN_TIMEOUT:-30}" \
      --max-requests 2000 --max-requests-jitter 200 \
      --forwarded-allow-ips "${FORWARDED_ALLOW_IPS:-127.0.0.1}"
    ;;
  worker)
    exec python manage.py procesar_trabajos
    ;;
  migrate)
    exec python manage.py migrate --noinput
    ;;
  release)
    # Paso de publicación: migraciones y catálogo (idempotente, atómico).
    python manage.py migrate --noinput
    python herramientas/importar_catalogo.py data/catalogo_udec_2027.json --aplicar
    exec python herramientas/enriquecer_catalogo.py --aplicar
    ;;
  manage)
    shift
    exec python manage.py "$@"
    ;;
  *)
    exec "$@"
    ;;
esac
