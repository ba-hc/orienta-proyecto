"""Genera el borrador de diapositivas de la defensa E5 del 03-12-2026.

Histórico: lo reemplazan docs/E5/Defensa_Final.pptx y Guion_Defensa.md del 10-12-2026.
Ejecutarlo sobrescribe esa versión con el borrador de 15 láminas.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "docs" / "E5" / "Defensa_Final.pptx"
LOGO = RAIZ / "docs" / "identidad" / "UdeC_horizontal.png"

AZUL = "223C6A"
ORO = "E69B0A"
TINTA = "142840"
GRIS = "53677B"
PALIDO = "F3F6F9"
VERDE = "087F7C"
ROJO = "A33A2B"


def texto(slide, valor, x, y, w, h, tam=20, color=TINTA, negrita=False, fuente="Roboto"):
    caja = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    marco = caja.text_frame
    marco.word_wrap = True
    marco.margin_left = marco.margin_right = 0
    marco.margin_top = marco.margin_bottom = 0
    for indice, linea in enumerate(valor.split("\n")):
        parrafo = marco.paragraphs[0] if indice == 0 else marco.add_paragraph()
        parrafo.text = linea
        parrafo.font.name = fuente
        parrafo.font.size = Pt(tam)
        parrafo.font.bold = negrita
        parrafo.font.color.rgb = RGBColor.from_string(color)
        parrafo.space_after = Pt(8)
    return caja


def rect(slide, x, y, w, h, relleno, borde=None):
    forma = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    forma.fill.solid()
    forma.fill.fore_color.rgb = RGBColor.from_string(relleno)
    if borde:
        forma.line.color.rgb = RGBColor.from_string(borde)
    else:
        forma.line.fill.background()
    return forma


def lamina(prs, titulo, fuente="", notas=""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(255, 255, 255)
    texto(slide, titulo, 0.65, 0.45, 12.0, 0.95, 30, AZUL, True, "Poppins")
    rect(slide, 0.65, 1.50, 12.0, 0.035, ORO)
    texto(slide, "Orienta · Grupo 9 · Defensa E5", 0.65, 7.10, 8.5, 0.2, 10, GRIS)
    texto(slide, str(len(prs.slides)), 12.25, 7.06, 0.4, 0.25, 11, GRIS)
    if fuente:
        texto(slide, fuente, 0.65, 6.68, 11.9, 0.33, 9, GRIS)
    slide.notes_slide.notes_text_frame.text = notas
    return slide


def tabla(slide, encabezados, filas, y=2.0, h=3.0, anchos=None, tam=15):
    forma = slide.shapes.add_table(
        len(filas) + 1, len(encabezados), Inches(0.65), Inches(y), Inches(12), Inches(h)
    )
    t = forma.table
    if anchos:
        for columna, ancho in zip(t.columns, anchos):
            columna.width = Inches(ancho)
    for fila, valores in enumerate([encabezados, *filas]):
        for columna, valor in enumerate(valores):
            celda = t.cell(fila, columna)
            celda.text = str(valor)
            celda.margin_left = celda.margin_right = Inches(0.12)
            celda.margin_top = Inches(0.08)
            celda.fill.solid()
            celda.fill.fore_color.rgb = RGBColor.from_string(
                AZUL if fila == 0 else (PALIDO if fila % 2 else "FFFFFF")
            )
            for parrafo in celda.text_frame.paragraphs:
                parrafo.font.name = "Roboto"
                parrafo.font.size = Pt(tam)
                parrafo.font.bold = fila == 0
                parrafo.font.color.rgb = RGBColor.from_string("FFFFFF" if fila == 0 else TINTA)
    return t


def cifra(slide, valor, etiqueta, x, y, color=AZUL, ancho=2.7):
    texto(slide, valor, x, y, ancho, 0.7, 34, color, True, "Poppins")
    texto(slide, etiqueta, x, y + 0.72, ancho, 0.7, 13, GRIS)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

# 1 · Portada
s = prs.slides.add_slide(prs.slide_layouts[6])
s.background.fill.solid()
s.background.fill.fore_color.rgb = RGBColor(255, 255, 255)
rect(s, 0, 0, 0.18, 7.5, ORO)
texto(s, "Orienta", 0.8, 0.9, 7.0, 1.1, 46, AZUL, True, "Poppins")
texto(
    s,
    "Explorar intereses, ordenar prioridades\ny comparar dos ofertas.",
    0.8,
    2.0,
    8.4,
    1.8,
    30,
    TINTA,
    True,
    "Poppins",
)
texto(s, "Defensa final E5 · 15 minutos + 10 de preguntas", 0.8, 4.05, 8.0, 0.5, 18, GRIS)
texto(
    s,
    "Jorge Slimming · Benjamín Henríquez · Mauro Muñoz\nDiego Gutiérrez · Lucas Morales",
    0.8,
    4.8,
    8.2,
    1.0,
    16,
    TINTA,
)
s.shapes.add_picture(str(LOGO), Inches(9.6), Inches(1.1), width=Inches(3.0))
texto(s, "Borrador de preparación · 03/12/2026", 0.8, 6.55, 7.0, 0.35, 11, GRIS)
s.notes_slide.notes_text_frame.text = (
    "Abrir con la frase del bloque 1. No mostrar credenciales. "
    "Versión congelada: registrar SHA antes del ensayo."
)

# 2 · Problema
s = lamina(
    prs,
    "Una decisión con información dispersa",
    "Encuesta E1: 156 estudiantes, muestra de conveniencia. Efecto no medido.",
    "Jorge: 50 s. 82/156 respuestas con alta identificación con el miedo a equivocarse (52,6 %).",
)
texto(
    s,
    "El estudiante compara nombres y duraciones,\npero no siempre distingue un dato faltante\nde un valor cero ni entiende qué cambia\nentre dos alternativas.",
    0.65,
    1.95,
    7.1,
    2.4,
    22,
)
rect(s, 8.15, 1.95, 4.45, 3.7, PALIDO)
texto(s, "Afectados", 8.45, 2.15, 3.8, 0.4, 14, ORO, True, "Poppins")
texto(
    s,
    "Estudiante de 3.º/4.º medio\nApoderado/a\nOrientador/a o docente\nEquipo del proyecto",
    8.45,
    2.62,
    3.8,
    2.0,
    17,
)
texto(s, "Puede ser menor de edad: minimización de datos.", 8.45, 4.8, 3.8, 0.7, 12, GRIS)
texto(s, "No prometemos reducir abandono ni acertar una vocación.", 0.65, 5.55, 7.1, 0.8, 14, GRIS)

# 3 · Alcance
s = lamina(
    prs,
    "Qué es y qué no es Orienta",
    "SRS E3, matriz de requisitos y decisión de alcance.",
    "Jorge: 45 s. Enfatizar que la ficha es exploratoria y que no hay ranking.",
)
rect(s, 0.65, 1.9, 5.85, 4.0, PALIDO)
texto(s, "Sí", 0.95, 2.05, 2.0, 0.4, 18, VERDE, True, "Poppins")
texto(
    s,
    "Ficha original de 12 ítems\nResumen autodescriptivo\nPrioridades explícitas\nCatálogo UdeC 2027 de 91 ofertas\nComparación factual de dos ofertas\nPersistencia y supresión propia",
    0.95,
    2.55,
    5.2,
    3.4,
    18,
)
rect(s, 6.85, 1.9, 5.8, 4.0, PALIDO)
texto(s, "No", 7.15, 2.05, 2.0, 0.4, 18, ROJO, True, "Poppins")
texto(
    s,
    "Ranking ni carrera ganadora\nDiagnóstico ni test validado\nChat de IA ni recomendación\nPago ni operación institucional\nDatos reales en la demo",
    7.15,
    2.55,
    5.2,
    3.4,
    18,
)
texto(
    s,
    "La ficha no es Mini-IP ni RIASEC. No tiene baremos chilenos.",
    0.65,
    6.02,
    11.9,
    0.35,
    12,
    GRIS,
)

# 4 · Requisitos
s = lamina(
    prs,
    "Requisitos: evolución y brechas declaradas",
    "SRS E3, Trazabilidad_RF_RB y Matriz_Requisitos.",
    "Benjamín: 50 s. RF-02 sigue abierto; no declarar equivalencia con instrumento validado.",
)
cifra(s, "19", "RF (17 E1 + RF-18/19)", 0.65, 2.0)
cifra(s, "21", "RNF", 4.1, 2.0)
cifra(s, "10", "reglas de negocio", 7.55, 2.0)
cifra(s, "7", "restricciones de diseño", 11.0, 2.0, ancho=1.8)
texto(
    s,
    "RF-02 · instrumento autorizado: la ficha original no es equivalente.\n"
    "RF-12/13 · implementación existe; prueba versionada incompleta.\n"
    "RF-18/19 · importación atómica y supresión propia, trazadas.",
    0.65,
    3.65,
    12.0,
    2.2,
    18,
)
texto(
    s,
    "Congelamiento final: depende de ACA-02 y de una decisión humana.",
    0.65,
    6.05,
    11.9,
    0.4,
    13,
    GRIS,
)

# 5 · Alternativas
s = lamina(
    prs,
    "Tres alternativas, una decisión reconstruible",
    "Dossier E2, Matriz_Decision_E2.csv y SRS E3 §3.",
    "Benjamín: 45 s. Los pesos son juicios de ingeniería, no un benchmark.",
)
tabla(
    s,
    ["Alternativa", "Enfoque", "Puntaje", "Decisión"],
    [
        ["ALT-1", "Monolito Django con estado propio", "3,95", "Elegida"],
        ["ALT-2", "Frontend / API / base separados", "3,60", "Descartada por operación"],
        ["ALT-3", "Proveedor vocacional externo", "2,20", "Descartada por licencia y costo"],
    ],
    y=2.0,
    h=2.7,
    anchos=[1.6, 5.4, 1.5, 3.5],
    tam=17,
)
texto(
    s,
    "Criterio: costo operativo para cinco roles, estado propio y verificabilidad.\n"
    "La matriz hace explícitos los pesos; no prueba que sea la mejor opción del mercado.",
    0.65,
    5.15,
    11.9,
    1.2,
    15,
)

# 6 · Arquitectura
s = lamina(
    prs,
    "Arquitectura y operación local",
    "SRS E3 §2 y §5; C4; README. PostgreSQL no probado.",
    "Mauro: 60 s. Declarar que es demo local, no operación institucional.",
)
cajas = [
    ("Navegador", "HTML, CSS y JS mínimo", 0.65),
    ("Django", "Vistas, dominio, catálogo", 3.70),
    ("Persistencia", "SQLite local; PostgreSQL objetivo", 6.75),
    ("Runtime", "Fuera de Git; claves en .runtime/", 9.80),
]
for titulo, detalle, x in cajas:
    rect(s, x, 2.0, 2.8, 2.2, PALIDO)
    texto(s, titulo, x + 0.22, 2.18, 2.5, 0.45, 18, AZUL, True, "Poppins")
    texto(s, detalle, x + 0.22, 2.75, 2.45, 1.2, 14, TINTA)
texto(
    s,
    "Monolito con un solo despliegue · importación por comando interno · respaldos privados\n"
    "Sin TLS público, KMS ni entornos diferenciados: brechas ENG-01/ENG-02.",
    0.65,
    4.75,
    11.9,
    1.0,
    16,
)
texto(s, "La demo no debe usarse con datos reales.", 0.65, 6.0, 11.9, 0.4, 14, ROJO, True)

# 7 · 3FN
s = lamina(
    prs,
    "Ciencias: descomposición 3FN/BCNF",
    "Ciencias_Ingenieria.md y modelo de datos. Razonamiento, no prueba automática.",
    "Mauro: 45 s. Las pruebas observan consecuencias, no demuestran normalización por sí solas.",
)
texto(s, "Relación universal", 0.65, 1.95, 3.3, 0.45, 17, ROJO, True, "Poppins")
texto(
    s,
    "Duplicaría fuente e identidad\nen cada respuesta.\n\nNo permite registrar una fuente\nsin inventar una respuesta.",
    0.65,
    2.45,
    4.0,
    2.2,
    15,
)
texto(s, "→", 4.7, 3.0, 0.7, 0.7, 34, ORO, True, "Poppins")
texto(s, "11 relaciones", 5.45, 1.95, 4.0, 0.45, 17, VERDE, True, "Poppins")
texto(
    s,
    "Campus · Career · Source · Offer · Datum\nProcess · InterestResponse · Priority\nSavedOffer · Comparison · AuditEvent",
    5.45,
    2.45,
    7.0,
    1.6,
    15,
)
texto(
    s,
    "Todo determinante no trivial es superclave → BCNF y 3FN bajo las dependencias declaradas.",
    0.65,
    5.15,
    11.9,
    0.8,
    16,
)
texto(
    s,
    "Restricciones: UNIQUE, CHECK y FK PROTECT; pruebas de duplicados y autocomparación.",
    0.65,
    5.95,
    11.9,
    0.5,
    13,
    GRIS,
)

# 8 · AES
s = lamina(
    prs,
    "Ciencias: AES-256-GCM por respuesta",
    "Ciencias_Ingenieria.md; pruebas negativas. No es certificación criptográfica.",
    "Mauro: 45 s. Nonce de 12 bytes, clave de 32, datos asociados UUID:ítem:versión.",
)
rect(s, 0.65, 1.95, 5.8, 3.5, PALIDO)
texto(s, "(C, T) = AES-256-GCM(K, N, M, A)", 0.95, 2.15, 5.3, 0.6, 20, AZUL, True, "Poppins")
texto(
    s,
    "K: 32 bytes\nN: 12 bytes aleatorios\nM: respuesta 1..5\nA: UUID : ítem : versión",
    0.95,
    2.85,
    5.2,
    2.2,
    17,
)
texto(s, "Qué prueba", 6.95, 1.95, 3.0, 0.4, 17, VERDE, True, "Poppins")
texto(
    s,
    "Etiqueta alterada → falla\nContexto cambiado → falla\nNonces distintos\nAcceso ajeno → rechazo\nCSRF ausente → rechazo",
    6.95,
    2.45,
    5.3,
    2.4,
    16,
)
texto(
    s,
    "No cubre todo SQLite, prioridades ni respaldos. Sin TLS público ni KMS.",
    0.65,
    5.75,
    11.9,
    0.6,
    14,
    ROJO,
)

# 9 · Demo
s = lamina(
    prs,
    "Demo end-to-end",
    "Guion_Demo E3 y Contingencia_Demo. Datos sintéticos; versión congelada.",
    "Benjamín: 180 s. Anunciar si el proceso está precargado. No borrar cuentas ajenas.",
)
pasos = [
    ("1", "Acceso", "Alias sintético, proceso propio"),
    ("2", "Intereses", "12 ítems y resumen"),
    ("3", "Prioridad", "Guardar; el resto sin definir"),
    ("4", "Catálogo", "Dos ofertas, fuente y guardado"),
    ("5", "Comparación", "Duración, prioridad, faltantes"),
    ("6", "Persistencia", "Salir y retomar"),
    ("7", "Supresión", "Solo la cuenta propia"),
]
for indice, (numero, titulo, detalle) in enumerate(pasos):
    columna = indice % 4
    fila = indice // 4
    x = 0.65 + columna * 3.1
    y = 2.0 + fila * 2.05
    rect(s, x, y, 2.85, 1.75, PALIDO)
    texto(s, numero, x + 0.18, y + 0.12, 0.5, 0.45, 22, ORO, True, "Poppins")
    texto(s, titulo, x + 0.65, y + 0.15, 2.0, 0.4, 15, AZUL, True, "Poppins")
    texto(s, detalle, x + 0.18, y + 0.75, 2.5, 0.8, 12, TINTA)
texto(
    s,
    "Sin ganador · los faltantes no son cero · la fuente se muestra",
    0.65,
    6.12,
    11.9,
    0.4,
    14,
    GRIS,
)

# 10 · Verificación
s = lamina(
    prs,
    "Verificación: cifras locales, límites explícitos",
    "evidencia/pruebas.log, cobertura.json, e2e.json, auditoria_web.json, carga.json, restauracion.json.",
    "Diego: 90 s. Distinguir medido en local de validado en operación.",
)
cifra(s, "24", "pruebas · suite en verde", 0.65, 1.95)
cifra(s, "98,34 %", "líneas · 89/92 ramas", 3.45, 1.95)
cifra(s, "697,2 ms", "p95 · 50 VU · 600 s", 6.5, 1.95)
cifra(s, "0", "fallos · 30.000 operaciones", 9.7, 1.95, VERDE)
texto(
    s,
    "4 recorridos E2E en Chromium y Firefox · 12 pantallas con axe sin violaciones automáticas\n"
    "Restauración: RTO 0,496 s sobre snapshot · RPO 24 h no operativo",
    0.65,
    3.65,
    11.9,
    1.0,
    15,
)
texto(
    s,
    "Parciales: R01, D02, S05, U01, P01/P02 · No acreditados: D01, S03, U02",
    0.65,
    5.05,
    11.9,
    0.5,
    15,
    ROJO,
    True,
)
texto(
    s,
    "Medición local sobre SQLite; no es latencia escolar ni capacidad institucional.",
    0.65,
    5.65,
    11.9,
    0.5,
    13,
    GRIS,
)

# 11 · Validación
s = lamina(
    prs,
    "Validación con usuarios: pendiente, no «casi completa»",
    "Validacion_Usuarios.md y RNF-U02. El CSV solo tiene encabezados.",
    "Lucas: 50 s. Las encuestas E1 no son usabilidad; tests y bots no son estudiantes.",
)
texto(s, "0", 0.65, 1.95, 2.2, 0.9, 54, ROJO, True, "Poppins")
texto(s, "sesiones de uso externo ejecutadas", 0.65, 2.9, 4.2, 0.8, 16, TINTA)
texto(
    s,
    "Protocolo listo\n5 tareas · consentimiento · éxito sin ayuda · tiempos · errores\nComprensión de faltantes y ausencia de ganador\nRegla de decisión 4/5 para RNF-U02",
    5.35,
    2.0,
    7.2,
    2.4,
    16,
)
texto(
    s,
    "Lo que existe: diseño del estudio y análisis que rechaza una planilla vacía.\n"
    "Lo que falta: personas, consentimiento y tiempo real.",
    0.65,
    4.75,
    11.9,
    1.1,
    16,
)
texto(
    s,
    "Datos sintéticos sirven para demo y pruebas; no acreditan adopción.",
    0.65,
    6.05,
    11.9,
    0.4,
    13,
    GRIS,
)

# 12 · Costos y riesgos
s = lamina(
    prs,
    "Costos, riesgos y continuidad",
    "Costos E4, Matriz_Riesgos y Costos_Riesgos_Plan E3.",
    "Lucas: 60 s. CLP 0 de desembolso nuevo no es costo total cero.",
)
tabla(
    s,
    ["Concepto", "Estado", "Lectura"],
    [
        ["Horas del equipo", "Sin registro por integrante", "No se calcula variación"],
        ["Desembolso nuevo", "CLP 0 acreditado", "Equipo y accesos existentes"],
        ["Valorización 400 HH", "CLP 5,49–6,59 millones", "Sensibilidad, no cotización"],
        ["Continuidad", "Sin responsable aceptado", "Runbook local, no operación"],
    ],
    y=1.95,
    h=2.6,
    anchos=[3.6, 4.4, 4.0],
    tam=15,
)
texto(
    s,
    "Riesgos abiertos: datos sin vigencia · validación ausente · menores · SQLite · fuentes · continuidad",
    0.65,
    4.95,
    11.9,
    0.8,
    15,
)
texto(
    s,
    "Caja máxima E1: CLP 100.000 · sin financiamiento externo demostrado.",
    0.65,
    5.85,
    11.9,
    0.4,
    13,
    GRIS,
)

# 13 · Ética
s = lamina(
    prs,
    "Ética, licencias y decisiones abiertas",
    "Exposicion_y_Licencias H1, Declaracion_IA E4 y Diagnostico_H2.",
    "Jorge: 60 s. No afirmar permiso de marca ni licencia de redistribución.",
)
decisiones = [
    "Visibilidad y licencia del repositorio",
    "Permiso de la marca UdeC",
    "Metadatos de documentos y terceros",
    "Instrumento autorizado para RF-02",
    "Tratamiento de datos de menores",
    "Operación, TLS y responsable de incidentes",
]
for indice, decision in enumerate(decisiones):
    columna = indice % 2
    fila = indice // 2
    x = 0.65 + columna * 6.15
    y = 2.0 + fila * 1.05
    rect(s, x, y, 0.12, 0.7, ORO)
    texto(s, decision, x + 0.3, y + 0.1, 5.6, 0.6, 16, TINTA)
texto(
    s,
    "Decidido: sin ranking, diagnóstico, chat, pago ni recomendación.\n"
    "Decidido: no inventar participantes, firmas, horas ni aprobaciones.",
    0.65,
    5.55,
    11.9,
    1.0,
    15,
    AZUL,
)

# 14 · Conclusiones
s = lamina(
    prs,
    "Conclusiones: demo verificada, validación pendiente",
    "Informe E4 y Matriz_R4. No es una autoevaluación oficial.",
    "Jorge: 60 s. Cerrar con lo logrado y lo que falta, sin grandilocuencia.",
)
texto(s, "Logrado", 0.65, 1.95, 3.0, 0.45, 18, VERDE, True, "Poppins")
texto(
    s,
    "Recorrido completo y persistente\nAislamiento por propietario\nCifrado de respuestas\nCatálogo 2027 importable\nComparación sin ganador\n79 activos E2 verificados",
    0.65,
    2.45,
    5.6,
    2.8,
    16,
)
texto(s, "Pendiente", 6.95, 1.95, 3.0, 0.45, 18, ROJO, True, "Poppins")
texto(
    s,
    "Validación con estudiantes\nInstrumento autorizado (RF-02)\nTLS y cifrado integral\nPostgreSQL y segundo operador\nLicencia y marca UdeC\nHH, actas y reflexiones",
    6.95,
    2.45,
    5.6,
    2.8,
    16,
)
texto(
    s,
    "Aprendizaje: congelar requisitos antes de construir; separar entornos desde el inicio;\nvalidar en paralelo; registrar horas y actas durante el semestre.",
    0.65,
    5.55,
    11.9,
    0.9,
    14,
    GRIS,
)

# 15 · Cierre
s = prs.slides.add_slide(prs.slide_layouts[6])
s.background.fill.solid()
s.background.fill.fore_color.rgb = RGBColor.from_string(AZUL)
rect(s, 0, 0, 0.18, 7.5, ORO)
texto(s, "Gracias", 0.9, 1.4, 8.0, 1.2, 52, "FFFFFF", True, "Poppins")
texto(s, "Preguntas", 0.9, 2.7, 8.0, 0.9, 30, "FFFFFF", True, "Poppins")
texto(
    s,
    "Respondemos con la evidencia y declaramos lo que no medimos.",
    0.9,
    3.8,
    10.5,
    0.8,
    20,
    "E8EEF5",
)
texto(
    s,
    "Jorge Slimming · Benjamín Henríquez · Mauro Muñoz\nDiego Gutiérrez · Lucas Morales",
    0.9,
    4.9,
    8.5,
    1.0,
    15,
    "C9D4E4",
)
texto(s, "Orienta · Grupo 9 · Defensa E5", 0.9, 6.55, 8.0, 0.35, 11, "C9D4E4")
s.notes_slide.notes_text_frame.text = "Cierre de 20 s y paso a preguntas. No agregar cifras nuevas."

SALIDA.parent.mkdir(parents=True, exist_ok=True)
prs.save(SALIDA)
print(f"Guardado: {SALIDA} ({len(prs.slides)} láminas)")
