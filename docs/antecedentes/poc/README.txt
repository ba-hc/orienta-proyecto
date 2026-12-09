ORIENTA / PRUEBA DE CONCEPTO TÉCNICA E2

PROPÓSITO
Reducir la incertidumbre de una aplicación integrada: entrada válida → estado
guardado → consulta de datos con procedencia → comparación → recuperación.
Datos y tres ítems completamente sintéticos. No es un test vocacional ni el MVP.

ENTORNO REAL DE LA EJECUCIÓN INCLUIDA
Python 3.12.14, Django 5.2.18, cryptography 50.0.2, Linux, SQLite.
15 contratos técnicos pasaron el 26/10/2026; ver resultados_poc.json y registro_pruebas.txt.
También se verificó el recorrido en el navegador; ver evidencia_navegador.jpg.
El diseño del MVP propone PostgreSQL, que no se probó en esta PoC.

REPRODUCIR (Linux/macOS, Python 3.12 recomendado)
Desde esta carpeta 04_PoC, ejecutar una línea cada vez:

  python3 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
  .venv/bin/python init_demo.py
  .venv/bin/python run_checks.py
  .venv/bin/python manage.py runserver 127.0.0.1:8893 --noreload

La instalación de paquetes requiere acceso al registro de Python.
Abrir http://127.0.0.1:8893/ . Si el puerto está ocupado, escoger otro puerto local
y abrir esa dirección; no detener un servicio ajeno. Parar esta demo con Ctrl+C.
No exponer el servidor a internet ni usar 0.0.0.0.

RECORRIDO EN NAVEGADOR
1. Crear un alias ficticio (sin nombre, RUT ni correo real) y clave de prueba ≥12 caracteres.
2. Seleccionar valores técnicos 2, 4, 5; prioridad Duración; ofertas A y B distintas.
3. Guardar y comparar: 10 vs 8 semestres, diferencia 2; dato de empleabilidad ausente.
4. Salir y retomar con el mismo alias/clave. Reaparecen respuestas, prioridad y par.
No se incluyen cuentas ni contraseñas preparadas en este paquete.

QUÉ HACEN LAS PRUEBAS
01: guardado, salida, reautenticación real y recuperación.
02–03: incompletitud/escala/par inválidos no sobreescriben el estado.
04–05: faltantes explícitos y rechazo de diferencias con unidades incompatibles.
06–09: lectura/escritura anónimas o ajenas y sesiones vencidas/manipuladas.
10–11: CSRF en escritura y contraseña incorrecta.
12–13: alteración de ciphertext, nonce distinto y vinculación al ID de proceso.
14–15: creación aislada y entrada HTML inválida/escapada.
La base de pruebas está aislada; las pruebas no usan la cuenta de navegador.

SECRETOS Y ESTADO LOCAL
init_demo.py crea .runtime/ con permisos privados y claves aleatorias por instalación.
No sobrescribe claves ya creadas. No borrar las claves si se quiere recuperar datos.
Sin la clave de payload no puede descifrarse el contenido existente.
Esas claves, bases de datos y entornos locales no se distribuyen en el ZIP.
Para ejecutar con runtime en otra carpeta, definir ORIENTA_RUNTIME_DIR de forma
consistente en init_demo.py, run_checks.py y manage.py.

SEGURIDAD Y LÍMITES REALES
Sesiones de servidor, hash de contraseñas provisto por Django, CSRF, autorización
por propietario y cifrado AES-256-GCM del contenido del proceso con AAD por ID.
Se usan consultas ORM y el renderizado escapa contenido. Una cuenta ajena recibe
404 en lectura/escritura; sesión ausente o inválida, 401; ciphertext alterado, 503.

El cifrado del payload NO cifra todo SQLite, identidades, sesiones o respaldos.
El HTTP local NO satisface el HTTPS del piloto. Falta configurar cifrado integral,
secretos/rotación, política de cuenta y recuperación, limitación de intentos,
operación, auditoría y verificación de configuración antes de datos reales.
Las claves junto al runtime son una simplificación local, no un gestor de secretos.

La fixture usa example.invalid, dominio sin fuentes académicas reales. La prioridad
no genera puntajes de compatibilidad ni clasifica carreras. La PoC no calcula un
perfil psicológico y no acredita el permiso de un instrumento de terceros.

No hay prueba de carga, muestra de usabilidad, conformidad WCAG, fuente oficial,
3FN completa, restauración, CI remota ni despliegue productivo acreditados.
No son conclusiones comparativas de rendimiento entre ALT-1, ALT-2 y ALT-3.

ORGANIZACIÓN DEL CÓDIGO
settings.py: configuración de loopback y runtime.
models.py: persistencia técnica simplificada (Process y Offer).
domain.py: cifrado del contenido y reglas factuales de comparación.
views.py / templates/: entrada, sesión, permiso por propietario y pantallas.
tests.py / run_checks.py: contratos en frontera HTTP y evidencia JSON.
fixture.json: dos ofertas sintéticas con unidad, ciclo y procedencia técnica.

La representación JSON de la fixture no sustituye el modelo lógico de Mauro.
Este código fue generado y revisado localmente con apoyo de Codex; estudiar sus
límites y comprenderlo antes de presentarlo como parte del proyecto.
