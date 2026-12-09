-- Modelo lógico E2. Dialecto de comprobación: SQLite con claves foráneas.
-- El MVP propone PostgreSQL; tipos/DDL de migración se validarán en E3.
PRAGMA foreign_keys=ON;
CREATE TABLE titular(id TEXT PRIMARY KEY, referencia_credencial TEXT NOT NULL UNIQUE);
CREATE TABLE proceso(id TEXT PRIMARY KEY, titular_id TEXT NOT NULL REFERENCES titular(id), estado TEXT NOT NULL CHECK(estado IN ('activo','cerrado')), creado TEXT NOT NULL);
CREATE TABLE instrumento(id TEXT PRIMARY KEY, nombre TEXT NOT NULL, fuente TEXT NOT NULL);
CREATE TABLE instrumento_version(id TEXT PRIMARY KEY, instrumento_id TEXT NOT NULL REFERENCES instrumento(id), version TEXT NOT NULL, idioma TEXT NOT NULL, licencia_url TEXT NOT NULL, permiso TEXT NOT NULL CHECK(permiso IN ('verificado','pendiente','sintetico')), UNIQUE(instrumento_id,version,idioma));
CREATE TABLE item(id TEXT PRIMARY KEY, version_id TEXT NOT NULL REFERENCES instrumento_version(id), codigo TEXT NOT NULL, minimo INTEGER NOT NULL, maximo INTEGER NOT NULL, CHECK(minimo<maximo), UNIQUE(version_id,codigo));
CREATE TABLE aplicacion(id TEXT PRIMARY KEY, proceso_id TEXT NOT NULL REFERENCES proceso(id), version_id TEXT NOT NULL REFERENCES instrumento_version(id), estado TEXT NOT NULL CHECK(estado IN ('borrador','completa')));
CREATE TABLE respuesta(aplicacion_id TEXT NOT NULL REFERENCES aplicacion(id) ON DELETE CASCADE, item_id TEXT NOT NULL REFERENCES item(id), valor INTEGER NOT NULL, PRIMARY KEY(aplicacion_id,item_id));
CREATE TABLE criterio(codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL);
CREATE TABLE prioridad(proceso_id TEXT NOT NULL REFERENCES proceso(id) ON DELETE CASCADE, criterio_codigo TEXT NOT NULL REFERENCES criterio(codigo), nivel INTEGER NOT NULL CHECK(nivel BETWEEN 1 AND 3), PRIMARY KEY(proceso_id,criterio_codigo));
CREATE TABLE institucion(id TEXT PRIMARY KEY, nombre TEXT NOT NULL);
CREATE TABLE campus(id TEXT PRIMARY KEY, institucion_id TEXT NOT NULL REFERENCES institucion(id), nombre TEXT NOT NULL, UNIQUE(institucion_id,nombre));
CREATE TABLE carrera(id TEXT PRIMARY KEY, nombre TEXT NOT NULL);
-- Campus determina institución; no duplicar institución en oferta (CI-1).
CREATE TABLE oferta(id TEXT PRIMARY KEY, carrera_id TEXT NOT NULL REFERENCES carrera(id), campus_id TEXT NOT NULL REFERENCES campus(id), codigo_oficial TEXT NOT NULL, ciclo INTEGER NOT NULL CHECK(ciclo BETWEEN 2000 AND 2200), UNIQUE(campus_id,codigo_oficial,ciclo));
CREATE TABLE catalogo_version(id TEXT PRIMARY KEY, etiqueta TEXT NOT NULL UNIQUE, creado TEXT NOT NULL);
CREATE TABLE oferta_revision(id TEXT PRIMARY KEY, oferta_id TEXT NOT NULL REFERENCES oferta(id), catalogo_id TEXT NOT NULL REFERENCES catalogo_version(id), UNIQUE(oferta_id,catalogo_id));
CREATE TABLE fuente(id TEXT PRIMARY KEY, url TEXT NOT NULL, titulo TEXT NOT NULL, consultado TEXT NOT NULL, hash_documento TEXT);
CREATE TABLE definicion(codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, significado TEXT NOT NULL);
-- Período/unidad pertenecen a esta observación; no se infieren solo del código.
CREATE TABLE dato(id TEXT PRIMARY KEY, revision_id TEXT NOT NULL REFERENCES oferta_revision(id), definicion_codigo TEXT NOT NULL REFERENCES definicion(codigo), periodo TEXT NOT NULL, unidad TEXT NOT NULL, valor NUMERIC, estado TEXT NOT NULL CHECK(estado IN ('disponible','ausente','incompatible')), fuente_id TEXT REFERENCES fuente(id), CHECK((estado='disponible' AND valor IS NOT NULL AND fuente_id IS NOT NULL) OR (estado IN ('ausente','incompatible') AND valor IS NULL)), UNIQUE(revision_id,definicion_codigo,periodo));
CREATE TABLE guardado(proceso_id TEXT NOT NULL REFERENCES proceso(id) ON DELETE CASCADE, oferta_id TEXT NOT NULL REFERENCES oferta(id), creado TEXT NOT NULL, PRIMARY KEY(proceso_id,oferta_id));
CREATE TABLE comparacion(id TEXT PRIMARY KEY, proceso_id TEXT NOT NULL REFERENCES proceso(id), revision_a TEXT NOT NULL REFERENCES oferta_revision(id), revision_b TEXT NOT NULL REFERENCES oferta_revision(id), creado TEXT NOT NULL, CHECK(revision_a<>revision_b));
CREATE INDEX idx_proceso_titular ON proceso(titular_id);
CREATE INDEX idx_oferta_ciclo ON oferta(ciclo,campus_id);
CREATE INDEX idx_dato_revision ON dato(revision_id);
CREATE TRIGGER respuesta_valida_insert BEFORE INSERT ON respuesta BEGIN
 SELECT CASE WHEN NOT EXISTS(SELECT 1 FROM aplicacion a JOIN item i ON i.id=NEW.item_id WHERE a.id=NEW.aplicacion_id AND a.version_id=i.version_id AND NEW.valor BETWEEN i.minimo AND i.maximo) THEN RAISE(ABORT,'item/version/escala incompatibles') END;
END;
CREATE TRIGGER respuesta_valida_update BEFORE UPDATE ON respuesta BEGIN
 SELECT CASE WHEN NOT EXISTS(SELECT 1 FROM aplicacion a JOIN item i ON i.id=NEW.item_id WHERE a.id=NEW.aplicacion_id AND a.version_id=i.version_id AND NEW.valor BETWEEN i.minimo AND i.maximo) THEN RAISE(ABORT,'item/version/escala incompatibles') END;
END;
CREATE TRIGGER version_aplicacion_inmutable BEFORE UPDATE OF version_id ON aplicacion WHEN EXISTS(SELECT 1 FROM respuesta WHERE aplicacion_id=OLD.id) BEGIN SELECT RAISE(ABORT,'aplicacion con respuestas: version inmutable'); END;
CREATE TRIGGER item_version_inmutable BEFORE UPDATE OF version_id,minimo,maximo ON item WHEN EXISTS(SELECT 1 FROM respuesta WHERE item_id=OLD.id) BEGIN SELECT RAISE(ABORT,'item utilizado: crear nueva version'); END;
CREATE TRIGGER comparacion_distinta_insert BEFORE INSERT ON comparacion BEGIN
 SELECT CASE WHEN (SELECT oferta_id FROM oferta_revision WHERE id=NEW.revision_a)=(SELECT oferta_id FROM oferta_revision WHERE id=NEW.revision_b) THEN RAISE(ABORT,'comparacion requiere ofertas distintas') END;
END;
CREATE TRIGGER comparacion_distinta_update BEFORE UPDATE ON comparacion BEGIN
 SELECT CASE WHEN (SELECT oferta_id FROM oferta_revision WHERE id=NEW.revision_a)=(SELECT oferta_id FROM oferta_revision WHERE id=NEW.revision_b) THEN RAISE(ABORT,'comparacion requiere ofertas distintas') END;
END;
-- Versiones de catálogo/datos publicados son snapshots: nuevas observaciones crean revisión.
CREATE TRIGGER dato_inmutable BEFORE UPDATE ON dato BEGIN SELECT RAISE(ABORT,'dato publicado inmutable: crear revision'); END;
CREATE TRIGGER revision_inmutable BEFORE UPDATE ON oferta_revision BEGIN SELECT RAISE(ABORT,'crear nueva revision'); END;
CREATE TRIGGER dato_comparado_no_borrar BEFORE DELETE ON dato WHEN EXISTS(SELECT 1 FROM comparacion WHERE revision_a=OLD.revision_id OR revision_b=OLD.revision_id) BEGIN SELECT RAISE(ABORT,'snapshot comparado no se elimina'); END;
CREATE TRIGGER dato_comparado_no_ampliar BEFORE INSERT ON dato WHEN EXISTS(SELECT 1 FROM comparacion WHERE revision_a=NEW.revision_id OR revision_b=NEW.revision_id) BEGIN SELECT RAISE(ABORT,'snapshot comparado cerrado: crear revision'); END;
CREATE TRIGGER fuente_utilizada_inmutable BEFORE UPDATE ON fuente WHEN EXISTS(SELECT 1 FROM dato WHERE fuente_id=OLD.id) BEGIN SELECT RAISE(ABORT,'fuente utilizada: crear nueva referencia'); END;
CREATE TRIGGER oferta_versionada_inmutable BEFORE UPDATE ON oferta WHEN EXISTS(SELECT 1 FROM oferta_revision WHERE oferta_id=OLD.id) BEGIN SELECT RAISE(ABORT,'oferta versionada: no cambiar identidad'); END;
CREATE TRIGGER definicion_utilizada_inmutable BEFORE UPDATE ON definicion WHEN EXISTS(SELECT 1 FROM dato WHERE definicion_codigo=OLD.codigo) BEGIN SELECT RAISE(ABORT,'definicion utilizada: crear nuevo codigo'); END;
