# Checklist de ensayo y defensa

Cada casilla se marca solo con una verificación observada. No se completa por memoria ni se marca «probado» porque el archivo existe.

## 1. Dos días antes

- [ ] Confirmar fecha, hora, sala o enlace y duración con la docente o coordinación.
- [ ] Confirmar disponibilidad de las cinco voces y un suplente por bloque crítico.
- [ ] Congelar la versión de demo: rama y commit `git rev-parse HEAD`; registrar el SHA en el acta.
- [ ] Verificar que el commit congelado tenga la suite en verde.
- [ ] Revisar que no haya secretos, `.runtime/`, bases locales ni archivos personales en el árbol versionado.
- [ ] Exportar las diapositivas a PDF como respaldo de lectura.
- [ ] Imprimir o tener a mano el guion, el checklist y el banco de preguntas.
- [ ] Confirmar que la docente autoriza o no el video contingente.

## 2. El día del ensayo · dos horas antes

- [ ] Crear un entorno limpio e instalar dependencias según README.
- [ ] Ejecutar migraciones, importar el catálogo y verificar `/health/`.
- [ ] Crear una cuenta sintética nueva; no reutilizar una cuenta personal.
- [ ] Responder los 30 ítems con una cuenta sintética, guardar dos ofertas y comprobar comparación y persistencia.
- [ ] Abrir la fuente PDF del catálogo y localizar al menos una página de respaldo.
- [ ] Probar la demo en el equipo y proyector que se usarán, no solo en el desarrollo.
- [ ] Probar teclado, foco visible y tamaño de texto a distancia de sala.
- [ ] Cerrar pestañas, notificaciones, correo y mensajería.
- [ ] Verificar que las diapositivas abran sin fuentes faltantes.

## 3. Quince minutos antes

- [ ] Servicio levantado y `/health/` responde.
- [ ] Cuenta sintética y contraseña disponibles sin mostrarlas en pantalla.
- [ ] Pestaña de catálogo y pestaña de comparación preparadas.
- [ ] Respaldo local del PDF del catálogo abierto en otra ventana.
- [ ] Cronómetro visible para quien modera, no para el público.
- [ ] Agua, cable de respaldo y adaptador de proyector disponibles.
- [ ] Decidir quién corta un bloque si se excede el tiempo.

## 4. Durante la defensa

- [ ] Anunciar si el proceso está precargado.
- [ ] No mostrar credenciales, claves, rutas privadas ni datos personales.
- [ ] Ejecutar la secuencia del [guion](Guion_Defensa.md) sin improvisar tecnicismos.
- [ ] Si falla algo, aplicar la [contingencia](Contingencia_Demo.md) y decir qué se está haciendo.
- [ ] Mantener el tiempo: 14:05 objetivo, 15:00 límite.
- [ ] Proteger el cierre profesional (bloques 16 a 18, desde 12:50).
- [ ] En preguntas, responder primero y luego matizar; no inventar cifras.

## 5. Después del ensayo

- [ ] Registrar duración observada por bloque y total.
- [ ] Registrar incidencias y cómo se resolvieron.
- [ ] Registrar preguntas que no se supieron responder y su dueño.
- [ ] Ajustar guion y diapositivas; no agregar afirmaciones sin evidencia.
- [ ] Completar el [acta](Acta_Ensayo.md) con fecha, participantes y acuerdos.
- [ ] Guardar el SHA de la versión ensayada y el PDF de las diapositivas.

## 6. Comandos de verificación técnica

```bash
# Versión que se va a defender
git rev-parse HEAD
git status --short

# Suite y cobertura
.venv/bin/coverage run --branch --source=orienta manage.py test tests --noinput
.venv/bin/coverage report

# Documentos y enlaces
python3 herramientas/verificar_e4.py
python3 herramientas/verificar_e5.py
python3 herramientas/verificar_antecedentes.py
```

Los resultados se anotan con fecha y SHA. Un comando que no se ejecutó no se marca como aprobado.

## 7. Criterio de ensayo válido

Un ensayo cuenta como válido solo si:

1. Participaron las cinco voces, en vivo o con suplente autorizado.
2. La demo se ejecutó de principio a fin sobre la versión congelada.
3. Se probó al menos una contingencia.
4. Se cronometró el total y se registró en el acta.
5. El acta tiene fecha, participantes y acuerdos verificables.

Un ensayo parcial se registra como parcial; no se convierte en «ensayado» por asistencia o por prueba técnica aislada.
