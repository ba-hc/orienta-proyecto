"""Respaldo cifrado y restauración (ENG-03). PostgreSQL con pg_dump/pg_restore; SQLite en dev.

Formato del archivo: ``ORBK1`` + motor (1 byte: p/s) + nonce (12) + AES-256-GCM(datos).
La clave ``ORIENTA_BACKUP_KEY`` es distinta de la de respuestas y se custodia fuera del
servidor; sin ella el respaldo es ilegible.
"""

from __future__ import annotations

import base64
import hashlib
import os
import shutil
import sqlite3
import subprocess
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings
from django.db import connections

MAGIC = b"ORBK1"


class BackupError(Exception):
    pass


def backup_key() -> bytes:
    raw = os.environ.get("ORIENTA_BACKUP_KEY")
    path = os.environ.get("ORIENTA_BACKUP_KEY_FILE")
    if not raw and path:
        raw = Path(path).read_text(encoding="utf-8").strip()
    if raw:
        key = base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))
        if len(key) != 32:
            raise BackupError("ORIENTA_BACKUP_KEY debe codificar 32 bytes.")
        return key
    if settings.IS_DEPLOYED:
        raise BackupError("ORIENTA_BACKUP_KEY es obligatoria en staging y prod.")
    # dev/ci: clave derivada, suficiente para simulacros con datos sintéticos.
    return hashlib.sha256(settings.PAYLOAD_KEY + b"orienta-backup-dev").digest()


def _engine() -> str:
    engine = settings.DATABASES["default"]["ENGINE"]
    if engine.endswith("postgresql"):
        return "p"
    if engine.endswith("sqlite3"):
        return "s"
    raise BackupError(f"Motor no soportado: {engine}")


def _pg_env() -> dict[str, str]:
    db = settings.DATABASES["default"]
    env = dict(os.environ)
    env.update(
        {
            "PGHOST": str(db.get("HOST") or "localhost"),
            "PGPORT": str(db.get("PORT") or 5432),
            "PGUSER": str(db.get("USER") or ""),
            "PGPASSWORD": str(db.get("PASSWORD") or ""),
            "PGDATABASE": str(db.get("NAME") or ""),
        }
    )
    sslmode = (db.get("OPTIONS") or {}).get("sslmode")
    if sslmode:
        env["PGSSLMODE"] = sslmode
    return env


def dump_bytes() -> tuple[str, bytes]:
    engine = _engine()
    if engine == "p":
        if not shutil.which("pg_dump"):
            raise BackupError("pg_dump no está disponible en PATH.")
        result = subprocess.run(
            ["pg_dump", "--format=custom", "--no-owner", "--no-privileges"],
            env=_pg_env(),
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            detail = result.stderr.decode("utf-8", "replace").strip()[-400:]
            raise BackupError(f"pg_dump falló: {detail}")
        return engine, result.stdout
    source = settings.DATABASES["default"]["NAME"]
    with tempfile.TemporaryDirectory() as temp:
        target = Path(temp) / "snapshot.sqlite3"
        with sqlite3.connect(source) as src, sqlite3.connect(target) as dst:
            src.backup(dst)
        return engine, target.read_bytes()


def encrypt(engine: str, data: bytes) -> bytes:
    nonce = os.urandom(12)
    aad = MAGIC + engine.encode()
    return MAGIC + engine.encode() + nonce + AESGCM(backup_key()).encrypt(nonce, data, aad)


def decrypt(blob: bytes) -> tuple[str, bytes]:
    if not blob.startswith(MAGIC):
        raise BackupError("Archivo de respaldo no reconocido.")
    engine = blob[5:6].decode()
    nonce, cipher = blob[6:18], blob[18:]
    return engine, AESGCM(backup_key()).decrypt(nonce, cipher, MAGIC + engine.encode())


def create_backup(directory: str | None = None) -> dict:
    from .models import BackupRecord

    target_dir = Path(directory or settings.ORIENTA_BACKUP_DIR)
    target_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    engine, data = dump_bytes()
    blob = encrypt(engine, data)
    path = target_dir / f"orienta-{stamp}.orbk"
    path.write_bytes(blob)
    os.chmod(path, 0o600)
    verified = decrypt(path.read_bytes())[1] == data
    tombstones = Path(settings.ORIENTA_TOMBSTONE_LOG)
    if tombstones.exists():
        shutil.copy2(tombstones, target_dir / f"supresiones-{stamp}.jsonl")
    digest = hashlib.sha256(blob).hexdigest()
    record = BackupRecord.objects.create(
        file_name=path.name, sha256=digest, size_bytes=len(blob), verified=verified
    )
    return {
        "file": str(path),
        "sha256": digest,
        "bytes": len(blob),
        "verified": verified,
        "record": record.pk,
    }


def prune(directory: str | None = None, days: int | None = None) -> int:
    target_dir = Path(directory or settings.ORIENTA_BACKUP_DIR)
    limit = datetime.now() - timedelta(days=days or settings.ORIENTA_BACKUP_RETENTION_DAYS)
    removed = 0
    for path in list(target_dir.glob("orienta-*.orbk")) + list(target_dir.glob("supresiones-*")):
        if datetime.fromtimestamp(path.stat().st_mtime) < limit:
            path.unlink()
            removed += 1
    return removed


def restore(path: str) -> str:
    engine, data = decrypt(Path(path).read_bytes())
    if engine != _engine():
        raise BackupError("El respaldo es de otro motor de base de datos.")
    connections.close_all()
    if engine == "p":
        result = subprocess.run(
            [
                "pg_restore",
                "--clean",
                "--if-exists",
                "--no-owner",
                "--no-privileges",
                "--single-transaction",
                "--dbname",
                _pg_env()["PGDATABASE"],
            ],
            input=data,
            env=_pg_env(),
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            detail = result.stderr.decode("utf-8", "replace").strip()[-400:]
            raise BackupError(f"pg_restore falló: {detail}")
    else:
        Path(settings.DATABASES["default"]["NAME"]).write_bytes(data)
    return engine


def merge_tombstones_from(directory: str | None = None) -> int:
    """Une al registro vigente las copias de lápidas guardadas junto a los respaldos."""
    target_dir = Path(directory or settings.ORIENTA_BACKUP_DIR)
    log = Path(settings.ORIENTA_TOMBSTONE_LOG)
    known = set(log.read_text(encoding="utf-8").splitlines()) if log.exists() else set()
    added = 0
    for copy in sorted(target_dir.glob("supresiones-*.jsonl")):
        for line in copy.read_text(encoding="utf-8").splitlines():
            if line.strip() and line not in known:
                log.parent.mkdir(parents=True, exist_ok=True)
                with log.open("a", encoding="utf-8") as handle:
                    handle.write(line + "\n")
                known.add(line)
                added += 1
    return added


def register_existing_backups(directory: str | None = None) -> int:
    """Tras restaurar, la tabla BackupRecord vuelve al estado del respaldo y pierde los
    registros posteriores (incluido el del propio respaldo). Se reconstruyen desde los
    archivos verificables del directorio, con su fecha de modificación."""
    from datetime import timezone as dt_timezone

    from .models import BackupRecord

    target_dir = Path(directory or settings.ORIENTA_BACKUP_DIR)
    known = set(BackupRecord.objects.values_list("file_name", flat=True))
    added = 0
    for path in sorted(target_dir.glob("orienta-*.orbk")):
        if path.name in known:
            continue
        blob = path.read_bytes()
        try:
            decrypt(blob)
            verified = True
        except Exception:
            verified = False
        record = BackupRecord.objects.create(
            file_name=path.name,
            sha256=hashlib.sha256(blob).hexdigest(),
            size_bytes=len(blob),
            verified=verified,
        )
        mtime = datetime.fromtimestamp(path.stat().st_mtime, tz=dt_timezone.utc)
        BackupRecord.objects.filter(pk=record.pk).update(created_at=mtime)
        added += 1
    return added
