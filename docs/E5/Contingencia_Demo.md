# Contingencia de la demo

Objetivo: terminar la demo aunque falle el entorno, sin inventar resultados ni presentar datos privados. Cada contingencia se prueba en el ensayo y se registra en el acta.

## 1. Versión y datos

| Elemento | Regla |
| --- | --- |
| Versión | Defender el commit congelado y registrado en el acta; no actualizar dependencias el día de la defensa |
| Datos | Solo sintéticos; alias ficticio, sin RUT, correos reales ni respuestas de estudiantes |
| Claves | En `.runtime/` o variable de entorno; nunca en diapositivas, Git, consola visible ni capturas |
| Catálogo | Snapshot local con hash; no depender de internet durante la demo |
| Capturas/video | Solo como respaldo y solo si la docente lo autoriza; no sustituyen la demo por defecto |

## 2. Plan A · entorno local en el equipo de la defensa

1. Activar el entorno y verificar `/health/`.
2. Abrir la cuenta sintética y ejecutar la secuencia del [guion](Guion_Defensa.md).
3. Al terminar, cerrar sesión y no borrar datos de otras cuentas.

Si el servicio no responde, pasar al plan B sin reiniciar todo el proceso ni improvisar una explicación larga.

## 3. Plan B · entorno local de respaldo

Preparar antes del ensayo:

- Copia del repositorio en el commit congelado, con dependencias instaladas.
- Base sintética ya migrada y catálogo importado.
- Cuenta de respaldo con proceso precargado.
- PDF del catálogo descargado.
- Diapositivas en PDF además de PPTX.

Activación: detener el servicio, levantar la copia de respaldo, verificar `/health/`, anunciar «estamos usando el entorno de respaldo, misma versión y mismos datos sintéticos» y continuar.

## 4. Plan C · demo guiada sin servidor

Solo si A y B fallan y la docente lo autoriza:

- Mostrar capturas o un video pregrabado del flujo real, identificando que es un respaldo.
- Explicar qué se estaba ejecutando y qué no se pudo mostrar.
- No afirmar que la interacción ocurrió en vivo.
- Registrar la incidencia y el tiempo perdido en el acta.

Un video no reemplaza la demo en vivo por defecto. La autorización se pide antes, no se asume.

## 5. Fallas específicas

| Falla | Acción | Qué decir |
| --- | --- | --- |
| `/health/` no responde | Revisar proceso, puerto y logs; pasar a B | «El servicio local no está respondiendo; levanto el respaldo» |
| Error 403 por CSRF | No desactivar CSRF; revisar origen y proxy; usar el flujo probado | «Es una defensa CSRF; el formulario legítimo debe funcionar con la política configurada» |
| Base bloqueada o corrupta | Restaurar snapshot sintético o pasar a B | «Restauro una copia sintética; no hay datos reales en juego» |
| Catálogo incompleto | Reimportar snapshot local; si falla, usar PDF | «El catálogo local se reimporta desde el snapshot; la fuente está descargada» |
| Fuente remota caída | Abrir PDF local y página citada | «No dependemos de la red; la copia local conserva la fuente» |
| Proyector o fuentes | Usar PDF de diapositivas y aumentar tamaño | «Cambio al PDF para conservar la composición» |
| Se acaba el tiempo | Recortar demo o ejemplos, no evidencia | «Aceleramos el recorrido; las cifras están en el informe» |
| Pregunta sin respuesta | Decir «no lo tenemos medido» y ofrecer el límite | No improvisar una cifra |

## 6. Frases prohibidas durante una contingencia

- «Esto normalmente funciona» sin explicar qué falló.
- «Los datos son reales» si son sintéticos.
- «Ya validamos con usuarios» si no hubo sesiones.
- «El video cuenta como demo en vivo».
- Cualquier cifra que no esté en el informe o en la evidencia.

## 7. Registro posterior

Anotar en el [acta](Acta_Ensayo.md): hora, falla, plan aplicado, tiempo perdido, impacto en la demo y acuerdo de corrección. Una contingencia no probada se declara como no probada.
