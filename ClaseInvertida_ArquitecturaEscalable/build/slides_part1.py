"""slides_part1.py — Portada, ruta de la clase, objetivos y fundamentos (1–12)."""

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION

from deck_lib import (INK, BODY, MUTED, ACCENT, ACCENT_D, BLUE, BLUE_D, TEAL,
                      TEAL_D, VIOLET, RED, GOLD, WHITE, PANEL, PANEL2, LINE,
                      CODE_BG, CODE_TX, FONT, MONO, SW, SH, ML, MR, CW,
                      MSO_ANCHOR as _A)


def build(d):
    # ------------------------------------------------------------------ 1
    s = d.title_slide(
        "Clase invertida modificada v2 · Nube y arquitecturas elásticas",
        "Arquitecturas Escalables en la Nube",
        "Elastic Load Balancing (ALB) y Auto Scaling: cómo diseñar aplicaciones "
        "que crecen, se resilien y se ajustan a la demanda real.",
        ["Universidad Nacional de Loja · Carrera de Computación",
         "Componente: Arquitecturas Escalables en la Nube (ALB + Auto Scaling)",
         "Duración estimada: 2 sesiones de 50 min · Material: presentación + "
         "laboratorio guiado + cuestionario",
         "Fuentes: documentación oficial de AWS, AWS Well-Architected Framework "
         "y literatura académica (ver diapositiva «Referencias»)"])
    d.notes(s, "Bienvenida (2 min). Presente el problema quebreaker: «la tienda "
               "funciona perfecto el martes y colapsa el Black Friday». En esta "
               "clase vamos a construir dos piezas que, juntas, hacen que una "
               "aplicación en la nube tolere picos de tráfico y fallencias de "
               "nodo: el balanceador (ALB) y el orquestador de capacidad "
               "(Auto Scaling). Aclarar desde el inicio que la clase es "
               "invertida: el material teórico se studia antes, hoy se "
               "trabaja con el laboratorio y el caso.")

    # ------------------------------------------------------------------ 2
    s, y = d.content_slide("Ruta de la clase: qué se hace antes, durante y después",
                           kicker="Metodología",
                           subtitle="Clase invertida: la lectura se adelanta, el tiempo presencial se dedica a construir, medir y discutir.")
    cards = [
        ("ANTES", "Pre-clase", BLUE,
         ["Lectura dirigida de las diapositivas 4–28 (conceptos, no memorizar).",
          "Video introductorio y lectura base del documento oficial AWS.",
          "Cuestionario de entrada de 8 preguntas (autoevaluación, sin nota).",
          "Traer una pregunta o un caso real de la carrera que escale mal."]),
        ("DURANTE", "Taller en el aula", ACCENT,
         ["Demostración guiada: crear ALB + Auto Scaling group (lab 60–90 min).",
          "Análisis de caso: «tienda online con pico de Black Friday».",
          "Discusión en grupos: ¿qué métrica escala y con qué riesgo?",
          "Cierre con quiz de salida (5 preguntas) y rúbrica de la entrega."]),
        ("DESPUÉS", "Consolidación", TEAL,
         ["Entrega: diagrama de arquitectura escalable de su caso + Terraform.",
          "Reporte de costo estimado (LCU del ALB + horas de instancia).",
          "Cuestionario final y autoevaluación de conceptos clave.",
          "Retroalimentación del docente y aplicación a la siguiente unidad."]),
    ]
    cw = (CW - 0.5) / 3
    for i, (kicker, title, col, items) in enumerate(cards):
        x = ML + i * (cw + 0.25)
        d.rect(s, x, y, cw, 3.9, fill=WHITE, line=LINE, lw=0.9)
        d.rect(s, x, y, cw, 0.42, fill=col)
        d.text(s, x + 0.2, y + 0.11, cw - 0.4, 0.3, kicker, size=12,
               color=WHITE, bold=True, space_after=0)
        d.text(s, x + 0.24, y + 0.62, cw - 0.48, 0.4, title, size=17,
               color=INK, bold=True, space_after=0)
        d.bullets(s, x + 0.24, y + 1.08, cw - 0.48, 2.6, items, size=12,
                  color=BODY, bullet_color=col, space_after=7)
    d.callout(s, ML, 5.98, CW, 0.82,
              "Criterio de éxito de la sesión: al finalizar, el estudiante debe "
              "poder explicar por qué una arquitectura con ALB y Auto Scaling "
              "es resiliente, justificar qué métrica de escalado conviene para su "
              "caso, y construir un esqueleto funcional en código.",
              label="Objetivo verificable de la clase")
    d.notes(s, "Explicar el contrato de la clase invertida: el material de "
               "lectura no se expone en clase, se aplica. Dejar claro el "
               "repositorio/entregable. Preguntar quién ya ha usado "
               "Auto Scaling en un laboratorio y qué le costó entender.")

    # ------------------------------------------------------------------ 3
    s, y = d.content_slide("Objetivos de aprendizaje", kicker="Propósito",
                           subtitle="Al terminar la unidad, el estudiante será capaz de:")
    d.bullets(s, ML, y + 0.05, 7.3, 3.6, [
        ("Distinguir escalabilidad de elasticidad y explicar por qué la nube "
         "cambia el cálculo de capacidad en una arquitectura tradicional [21]", 0),
        ("Describir la anatomía de un Application Load Balancer: listeners, "
         "reglas, target groups, targets y health checks [2][3]", 0),
        ("Configurar un ALB con enrutamiento por ruta y host, y leer el "
         "diagnóstico de salud de sus targets [6][29]", 0),
        ("Explicar cómo un Auto Scaling group decide lanzar o terminar "
         "instancias: capacidad mínima/deseada/máxima y políticas [7][8]", 0),
        ("Seleccionar la métrica de escalado correcta (CPU, "
         "ALBRequestCountPerTarget o metric propia) según el tipo de carga [9]", 0),
        ("Integrar ALB y Auto Scaling formando un circuito cerrado: registrar, "
         "probar salud, escalar y drenar tráfico [11][12]", 0),
        ("Diagnosticar los fallos típicos: 503 por health check mal configurado, "
         "por cadenas de security groups o por deriva de la métrica de escalado [13][23]", 0),
        ("Estimar el costo variable de la arquitectura (LCU + horas de "
         "instancia) y justificar el sobreaprovisionamiento vs. elasticidad [20]", 0),
    ], size=13.5, bullet_color=ACCENT, space_after=8)
    d.rect(s, 8.25, y + 0.05, 4.35, 4.5, fill=INK)
    d.text(s, 8.55, y + 0.3, 3.75, 0.4, "Rúbrica conceptual", size=15,
           color=ACCENT, bold=True, space_after=0)
    crit = [
        ("30%", "Explicar qué son arquitecturas escalables y por qué ALB + Auto "
                "Scaling son la base del cómputo elástico."),
        ("25%", "Configurar y explicar un ALB real: listener, reglas, health "
                "checks y enrutamiento."),
        ("25%", "Configurar un Auto Scaling group y su política de escalado "
                "con una métrica justificada."),
        ("20%", "Analizar costos, riesgos y antipatrones del diseño escalable."),
    ]
    yy = y + 0.82
    for pct, desc in crit:
        d.text(s, 8.55, yy, 0.95, 0.35, pct, size=19, color=WHITE, bold=True,
               space_after=0)
        d.text(s, 9.55, yy - 0.02, 2.8, 0.9, desc, size=11.5, color=PANEL2,
               line_spacing=1.15, space_after=0)
        yy += 0.95
    d.footer(s, "Objetivos alineados con la rúbrica de evaluación de la unidad")
    d.notes(s, "Leer los objetivos en voz alta y cobrar en el quiz de salida. "
               "El objetivo 5 y el 8 son los que más se confunden: la métrica de "
               "escalado y el costo. Insistir en que la rúbrica pondera la "
               "justificación, no la memorización de parámetros.")

    # ------------------------------------------------------------------ 4
    s, y = d.content_slide("El problema: la demanda no es plana",
                           kicker="Motivación",
                           subtitle="Sobreaprovisionar cuesta; subaprovisionar rompe la promesa de servicio. La nube permite ambas cosas… si el diseño lo permite.")
    cd = CategoryChartData()
    cd.categories = ["08:00", "10:00", "12:00", "14:00", "16:00", "18:00",
                     "20:00", "22:00", "00:00", "02:00"]
    cd.add_series("Demanda real (req/s)", (120, 180, 240, 260, 300, 900, 1400,
                                           950, 300, 150))
    cd.add_series("Capacidad fija (6 servidores)", (600, 600, 600, 600, 600, 600,
                                                     600, 600, 600, 600))
    cd.add_series("Capacidad elástica (Auto Scaling)", (150, 200, 250, 280, 320,
                                                         900, 1400, 950, 300, 150))
    gf = s.shapes.add_chart(XL_CHART_TYPE.LINE, Inches(ML), Inches(y + 0.02),
                            Inches(7.55), Inches(3.55), cd)
    ch = gf.chart
    ch.has_title = True
    ch.chart_title.text_frame.text = "Una tarde de promo: demanda vs. capacidad"
    ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(10)
    for srs, col in zip(ch.series, (ACCENT, RED, TEAL)):
        srs.format.line.color.rgb = col
        srs.format.line.width = Pt(2.25)
        srs.smooth = True
    va = ch.value_axis
    va.has_major_gridlines = True
    va.tick_labels.font.size = Pt(9)
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(9)
    d.text(s, ML, y + 3.62, 7.55, 0.4,
           "Capacidad fija desperdicia ~60 % del tiempo y colapsa en el pico; "
           "la capacidad elástica sigue la demanda.", size=11.5,
           color=MUTED, italic=True, space_after=0)

    d.card(s, 8.55, y + 0.02, 4.05, 1.5, "Sobreaprovisionar",
           "Se paga capacidad ociosa 24/7 para sobrevivir al pico. Coste fijo "
           "alto, riesgo de outage bajo.", accent=RED, icon="$")
    d.card(s, 8.55, y + 1.66, 4.05, 1.5, "Subaprovisionar",
           "Se escala a la baja y se degrada la latencia (colas) hasta caer. "
           "Coste bajo, riesgo de outage alto.", accent=GOLD, icon="!")
    d.card(s, 8.55, y + 3.3, 4.05, 1.4, "Elasticar (lo que veremos en esta clase)",
           "La capacidad sigue a la demanda: el ALB reparte, Auto Scaling "
           "agrupa y reduce. Se paga por uso real [21][24].",
           accent=TEAL, icon="↔")
    d.notes(s, "Punto de partida emocional: la gráfica es el hilo conductor de "
               "toda la clase. Preguntar al grupo: ¿cuántos servidores "
               "contratarían para esta curva? Con 6 fijos, el pico se pierde; "
               "con 14 fijos, se paga el doble todo el día. La respuesta "
               "correcta en la nube no es un número fijo sino una política. "
               "Dejar la gráfica unos segundos en la pizarra mental.")

    # ------------------------------------------------------------------ 5
    s, y = d.content_slide("Escalabilidad ≠ elasticidad",
                           kicker="Fundamentos",
                           subtitle="Dos palabras que la documentación de AWS usa con precisión y que conviene no confundir.")
    d.table(s, ML, y, 6.1, [
        ["", "Escalabilidad", "Elasticidad"],
        ["Definición AWS", "Medida de la capacidad de un sistema para crecer "
         "y absorber un aumento de demanda [21]",
         "Capacidad de adquirir recursos cuando se necesitan y liberarlos "
         "cuando ya no [21]"],
        ["Pregunta que responde", "¿Puede crecer mi sistema?",
         "¿Se ajusta solo a la demanda?"],
        ["Horizontal / vertical", "Añadir máquinas (out) o agrandar una "
         "(up) [24]", "Requiere horizontal: implica quitar y añadir"],
        ["Mecanismo", "Arquitectura, particionado, stateless [22]",
         "Auto Scaling + Load Balancing, con políticas y métricas [9][11]"],
        ["Coste", "Sube al crecer (inversión)", "Sube y baja con la demanda"],
    ], col_widths=[1.25, 2.45, 2.4], row_h=0.72, header_h=0.4, size=11,
        header_fill=INK, bold_col=0)
    d.callout(s, ML, y + 4.28, 6.1, 0.86,
              "Una app puede ser escalable y no ser elástica: si para crecer "
              "hay que comprar hardware, cambiar una AMI y reiniciar a mano, "
              "es escalable en teoría pero no elástica en la práctica [24].",
              label="Distinción clave para el examen", accent=ACCENT)
    d.card(s, 7.15, y, 5.45, 1.9, "Escalado vertical (scale up/down)",
           ["Una instancia más grande: t3.medium → t3.xlarge.",
            "Simple y sin tocar la app, pero tiene techo (largest instance) y "
            "no reparte el riesgo: si el nodo cae, cae todo.",
            "Útil para bases de datos o para un salto inicial."],
           accent=VIOLET, icon="↑")
    d.card(s, 7.15, y + 2.05, 5.45, 1.9, "Escalado horizontal (scale out/in)",
           ["Más o menos instancias idénticas detrás de un balanceador.",
            "Es el patrón que exige ALB + Auto Scaling: tolera fallos de nodo "
            "y se adapta a la carga [22][13].",
            "Requiere que la capa de aplicación sea stateless."],
           accent=TEAL, icon="↔")
    d.callout(s, 7.15, y + 4.1, 5.45, 1.04,
              "Regla práctica: si puedes añadir una instancia más sin tocar "
              "el código, ya tienes la mitad de la arquitectura escalable; "
              "la otra mitad es que el tráfico llegue a ella.",
              label="Puente hacia ALB", accent=BLUE,
              fill=RGBColor(0xEF, 0xF4, 0xFE))
    d.notes(s, "Momento de comprobación de comprensión: pedir definiciones "
               "propias de escalabilidad y elasticidad antes de mostrar la "
               "tabla. Referencia clave: definiciones del AWS Well-Architected "
               "Framework. Insistir en que «elástico» implica que el sistema "
               "debe ser capaz de devolver capacidad, no solo de añadirla.")

    # ------------------------------------------------------------------ 6
    s, y = d.content_slide("Vertical vs. horizontal: el coste de las dos decisiones",
                           kicker="Fundamentos",
                           subtitle="Comparación con el caso de una API REST en Python desplegada sobre EC2.")
    rows = [
        ["Criterio", "Escalado vertical", "Escalado horizontal"],
        ["Qué se toca", "El tipo de instancia (t3.medium → m6i.xlarge)",
         "El número de instancias (2 → 8)"],
        ["Estado de la app", "Tolera estado en memoria: no hay que refactorizar",
         "Exige stateless o estado externo (RDS/ElastiCache/DynamoDB) [17]"],
        ["Despliegue", "Requiere parar, redimensionar y reiniciar: ventana de caída",
         "Rolling: la instancia nueva entra al servicio mientras la vieja sale [12]"],
        ["Tolerancia a fallos", "Baja: un punto único de falla",
         "Alta: se pierde un nodo y el servicio sigue [28]"],
        ["Techo", "El mayor tipo de instancia disponible",
         "Prácticamente el límite de la región/cuota"],
        ["Costo", "Crece en saltos (discreto), no proporcional a la carga",
         "Crece casi linealmente con la demanda (pago por uso)"],
        ["Herramienta AWS", "Cambio de tipo de instancia + recommender",
         "Auto Scaling group + Launch Template + política [8]"],
    ]
    d.table(s, ML, y, CW, rows, col_widths=[1.5, 4.4, 5.9], row_h=0.53,
            header_h=0.4, size=11.5, header_fill=INK, bold_col=0)
    d.callout(s, ML, y + 4.45, CW, 0.82,
              "El error clásico del estudiante: diseñar la API con sesión en "
              "memoria (session de Flask/Django) y luego intentar escalarla "
              "horizontalmente. El balanceador|round robin mandará la mitad "
              "de las peticiones a un nodo que no conoce la sesión y el "
              "usuario perderá el carrito de compras.",
              label="Antipatrón que se evalúa", accent=RED,
              fill=RGBColor(0xFE, 0xF0, 0xF0))
    d.notes(s, "Usar el ejemplo de la API del proyecto de la unidad anterior: "
               "¿dónde está la sesión? Si está en un diccionario en memoria, "
               "no se puede escalar horizontalmente. La solución (offload de "
               "sesión a ElastiCache/DynamoDB o JWT) es el puente al "
               "siguiente bloque.")

    # ------------------------------------------------------------------ 7
    s, y = d.content_slide("El requisito previo: que la aplicación no guarde estado",
                           kicker="Fundamentos",
                           subtitle="Auto Scaling no escala código con estado; escala replicas idénticas. El estado debe vivir fuera.")
    d.text(s, ML, y, 7.4, 0.4,
           "Arquitectura stateless recomendada para el nivel web/API:",
           size=14, color=INK, bold=True, space_after=0)
    # diagrama stateless
    d.box(s, ML, y + 0.5, 1.5, 1.0, "Cliente", "navegador / app",
          fill=PANEL, line=LINE, color=INK, size=13)
    d.arrow(s, ML + 1.55, y + 1.0, ML + 2.15, y + 1.0, color=MUTED)
    d.box(s, ML + 2.2, y + 0.5, 1.75, 1.0, "ALB", "punto único de entrada",
          fill=RGBColor(0xE8, 0xEF, 0xFE), line=BLUE, color=BLUE_D, size=13)
    d.arrow(s, ML + 4.0, y + 1.0, ML + 4.6, y + 1.0, color=MUTED)
    for i in range(3):
        d.box(s, ML + 4.65 + i * 0.95, y + 0.5, 0.85, 1.0, f"EC2\n{i+1}",
              "stateless", fill=RGBColor(0xE6, 0xF7, 0xF5), line=TEAL,
              color=TEAL_D, size=11, sub_size=9)
    d.arrow(s, ML + 6.2, y + 1.55, ML + 6.2, y + 2.15, color=MUTED)
    d.box(s, ML + 4.35, y + 2.2, 2.2, 0.85, "Estado externo",
          "RDS · DynamoDB · ElastiCache", fill=RGBColor(0xFD, 0xF2, 0xE3),
          line=GOLD, color=ACCENT_D, size=12.5, sub_size=10)
    d.arrow(s, ML + 4.3, y + 2.62, ML + 3.5, y + 2.62, color=MUTED)
    d.box(s, ML + 1.6, y + 2.2, 1.85, 0.85, "S3 / CDN",
          "archivos estáticos", fill=PANEL, line=LINE, color=INK, size=12.5,
          sub_size=10)
    d.bullets(s, ML, y + 3.35, 7.4, 2.4, [
        ("Sesiones y cookies: usar tokens firmados (JWT) o un almacén "
         "externo como ElastiCache Redis / DynamoDB [17]", 0),
        ("Archivos de usuario: nunca en el disco de la instancia; van a S3 "
         "con URL prefirmada", 0),
        ("Configuración: fuera de la AMI (parámetros, secretos en Secrets "
         "Manager o variables de entorno inyectadas)", 0),
        ("Cargas: encola en SQS para que el trabajo lento no se quede pegado "
         "al nodo que puede morir", 0),
    ], size=12.5, bullet_color=TEAL, space_after=6)
    d.card(s, 8.35, y, 4.25, 2.0, "Qué se gana con stateless",
           ["Se puede reemplazar un nodo completo sin perder datos.",
            "El balanceador puede repartir carga sin pegajosidad (sticky "
            "sessions) y sin que el usuario perciba cambios.",
            "Auto Scaling puede terminar la instancia más antigua sin "
            "preocuparse de quién tenía qué sesión."], accent=TEAL, icon="✓")
    d.card(s, 8.35, y + 2.15, 4.25, 1.95, "Qué se pierde",
           ["Latencia extra al leer el estado externo (el «estado en la red»).",
            "Complejidad: dos componentes más que monitorear.",
            "Consistencia: el estado externo necesita su propia "
            "disponibilidad (RDS multi-AZ, ElastiCache replicado)."],
           accent=GOLD, icon="!")
    d.notes(s, "Insistir: no es opcional stateless. Auto Scaling puede matar "
               "una instancia en cualquier momento; si el estado está en "
               "memoria, el usuario pierde la sesión sin aviso. Referencia "
               "AWS Architecture Blog sobre convertir aplicaciones stateful "
               "en stateless. Preguntar: ¿dónde está la sesión del proyecto "
               "TFA? (cliente React + backend Node con Prisma).")

    # ------------------------------------------------------------------ 8
    s = d.section_slide("01", "Elastic Load Balancing",
                        "El punto de entrada único que reparte, protege y "
                        "dirige el tráfico hacia las instancias sanas.",
                        ["Qué es ELB y qué problema resuelve",
                         "Tipos de balanceadores y cuándo usar cada uno",
                         "Anatomía del ALB: listener → regla → target group → target",
                         "Health checks, enrutamiento y diagnóstico"])
    d.notes(s, "Introducir el bloque 1. Idea-fuerza: el balanceador es el "
               "«guardia de entrada» del sistema. Nunca se habla de él como "
               "de un simple repartidor: además reparte, filtra, descifra TLS "
               "y decide la salud de cada nodo.")

    # ------------------------------------------------------------------ 9
    s, y = d.content_slide("Qué es Elastic Load Balancing",
                           kicker="ELB — fundamentos",
                           subtitle="Un servicio administrado que reparte el tráfico entrante entre múltiples targets en una o más Availability Zones.")
    d.bullets(s, ML, y, 6.9, 3.3, [
        ("Reparte el tráfico entrante entre EC2, contenedores, IPs o funciones "
         "Lambda [1][2]", 0),
        ("Monitorea la salud de los targets y enruta solo hacia los sanos: "
         "si un nodo muere, el tráfico deja de llegarle sin intervención "
         "humana [1][5]", 0),
        ("Actúa como punto único de contacto para los clientes: la IP/hostname "
         "público es estable aunque cambien las instancias detrás [1]", 0),
        ("Descarga la terminación TLS (SSL offloading) y la gestión de "
         "certificados, liberando CPU de la aplicación [13]", 0),
        ("Su propia capacidad es elástica: escala con el tráfico entrante "
         "sin que el usuario administre nodos [1]", 0),
        ("Se integra nativamente con Auto Scaling: registra y deregistra "
         "instancias automáticamente [11][17]", 0),
    ], size=13.5, bullet_color=BLUE, space_after=8)
    # diagrama ELB simple
    bx = 8.0
    d.rect(s, bx, y, 4.6, 3.55, fill=PANEL)
    d.text(s, bx + 0.25, y + 0.18, 4.1, 0.3, "Flujo de una petición",
           size=13, color=INK, bold=True, space_after=0)
    d.box(s, bx + 0.3, y + 0.62, 1.15, 0.62, "Cliente", "IP pública",
          fill=WHITE, line=LINE, color=INK, size=11.5, sub_size=9.5)
    d.arrow(s, bx + 1.5, y + 0.93, bx + 2.0, y + 0.93, color=BLUE)
    d.box(s, bx + 2.05, y + 0.55, 1.15, 0.78, "ALB", "listener + regla",
          fill=RGBColor(0xE8, 0xEF, 0xFE), line=BLUE, color=BLUE_D, size=13,
          sub_size=9.5)
    d.arrow(s, bx + 2.62, y + 1.38, bx + 2.62, y + 1.75, color=BLUE)
    for i in range(3):
        d.box(s, bx + 0.55 + i * 1.42, y + 1.8, 1.25, 0.62,
              f"Target {i+1}", "healthy" if i != 2 else "unhealthy",
              fill=RGBColor(0xE6, 0xF7, 0xF5) if i != 2 else RGBColor(0xFE, 0xEC, 0xEC),
              line=TEAL if i != 2 else RED,
              color=TEAL_D if i != 2 else RED, size=11, sub_size=9.5)
    d.text(s, bx + 0.3, y + 2.58, 4.0, 0.8,
           "El target 3 falla sus health checks: sale de rotación y el ALB "
           "concentra el tráfico en los dos nodos sanos.",
           size=10.5, color=MUTED, line_spacing=1.15, space_after=0)
    d.callout(s, ML, y + 3.55, 6.9, 0.95,
              "En una AZ, un ALB crea un nodo por cada zona habilitada. AWS "
              "recomienda (y para ALB exige en la práctica) al menos dos "
              "Availability Zones: si una cae, el tráfico sigue fluyendo a la "
              "otra [5][18].",
              label="Disponibilidad multi-AZ", accent=BLUE,
              fill=RGBColor(0xEF, 0xF4, 0xFE))
    d.notes(s, "Insistir en la palabra «managed»: AWS opera los nodos del "
               "balanceador, su parcheo y su escalado. El estudiante no "
               "administra el balanceador, administra lo que hay detrás. "
               "Pregunta de comprobación: ¿qué pasa si todos los targets "
               "están unhealthy? (respuesta: fail open, se verá más adelante).")

    # ------------------------------------------------------------------ 10
    s, y = d.content_slide("Los cuatro tipos de balanceador de AWS",
                           kicker="ELB — tipos",
                           subtitle="No todos los balanceadores hacen lo mismo: elegirlos por protocolo, latencia y necesidades de ruteo.")
    rows = [
        ["Tipo", "Capa / protocolo", "Ruteo por contenido", "Target types",
         "Caso de uso típico", "Precio"],
        ["Application LB (ALB)", "Capa 7 · HTTP/HTTPS/gRPC",
         "Sí: host, path, método, headers, IP, query string [6]",
         "Instancia, IP, Lambda, App Runner",
         "Microservicios, APIs REST/GraphQL, contenedores, enrutamiento por ruta [13]",
         "Por hora + LCU [20]"],
        ["Network LB (NLB)", "Capa 4 · TCP/UDP/TLS",
         "No: solo puerto y IP estática",
         "Instancia, IP, Lambda (TCP)",
         "Latencia extrema, millones de conexiones, IP fija, UDP [13]",
         "Por hora + NLCU [20]"],
        ["Gateway LB (GWLB)", "Capa 3/4 · appliance",
         "No: cadena de appliances (firewall, IDS)",
         "Instancia, IP",
         "Inspección de seguridad, appliances de firewall como servicio",
         "Por hora + GLCU [20]"],
        ["Classic LB (CLB)", "Capa 4/7 · HTTP/HTTPS/TCP",
         "Limitado (pre-2020)",
         "Instancia",
         "Solo cargas heredadas; AWS recomienda migrar [1]",
         "Por hora + GB [20]"],
    ]
    d.table(s, ML, y, CW, rows, col_widths=[1.7, 1.75, 2.55, 1.75, 3.0, 1.15],
            row_h=0.86, header_h=0.42, size=10.5, header_fill=INK, bold_col=0)
    d.callout(s, ML, y + 4.4, CW, 0.92,
              "En esta clase nos concentramos en ALB porque es el que "
              "corresponde al tráfico HTTP/HTTPS de una API y el que integra "
              "con Auto Scaling mediante la métrica ALBRequestCountPerTarget "
              "por target group [9][13].",
              label="Foco de la unidad", accent=ACCENT)
    d.notes(s, "Tabla de decisión rápida: HTTP/HTTPS con ruteo por contenido → "
               "ALB. TCP con latencia mínima o IP fija → NLB. Appliances de "
               "seguridad → GWLB. CLB solo por cargas heredadas. Para la "
               "evaluación basta con justificar ALB y NLB.")

    # ------------------------------------------------------------------ 11
    s, y = d.content_slide("Anatomía de un Application Load Balancer",
                           kicker="ELB — componentes",
                           subtitle="Cuatro objetos que hay que configurar bien; casi todos los errores 503 nacen de una relación mal definida entre ellos.")
    # diagrama componentes
    d.rect(s, ML, y, CW, 3.15, fill=PANEL)
    d.box(s, ML + 0.35, y + 1.15, 1.25, 0.85, "Clientes", "internet / VPC",
          fill=WHITE, line=LINE, color=INK, size=12, sub_size=9.5)
    d.arrow(s, ML + 1.65, y + 1.57, ML + 2.25, y + 1.57, color=BLUE, lw=2)
    # ALB
    d.rect(s, ML + 2.3, y + 0.32, 3.55, 2.5, fill=WHITE, line=BLUE, lw=1.75)
    d.rect(s, ML + 2.3, y + 0.32, 3.55, 0.36, fill=BLUE)
    d.text(s, ML + 2.45, y + 0.4, 3.2, 0.25, "ALB — Application Load Balancer",
           size=11, color=WHITE, bold=True, space_after=0)
    d.box(s, ML + 2.5, y + 0.82, 1.4, 0.62, "Listener", ":80 / :443",
          fill=RGBColor(0xEF, 0xF4, 0xFE), line=BLUE, color=BLUE_D, size=11.5,
          sub_size=9)
    d.box(s, ML + 4.1, y + 0.82, 1.55, 0.62, "Reglas", "prioridad + condición",
          fill=RGBColor(0xEF, 0xF4, 0xFE), line=BLUE, color=BLUE_D, size=11.5,
          sub_size=9)
    d.text(s, ML + 2.5, y + 1.55, 3.15, 0.28,
           "«Si host = api.miapp.ec → TG-api»", size=10, color=MUTED,
           italic=True, space_after=0)
    d.box(s, ML + 2.5, y + 1.9, 1.4, 0.62, "Target group A", "api:8080",
          fill=RGBColor(0xE6, 0xF7, 0xF5), line=TEAL, color=TEAL_D, size=11,
          sub_size=9)
    d.box(s, ML + 4.1, y + 1.9, 1.55, 0.62, "Target group B", "web:80",
          fill=RGBColor(0xE6, 0xF7, 0xF5), line=TEAL, color=TEAL_D, size=11,
          sub_size=9)
    # targets
    d.arrow(s, ML + 5.9, y + 1.57, ML + 6.5, y + 1.57, color=TEAL, lw=2)
    d.box(s, ML + 6.55, y + 0.75, 1.35, 0.7, "Targets", "EC2 · IP · Lambda",
          fill=RGBColor(0xE6, 0xF7, 0xF5), line=TEAL, color=TEAL_D, size=11.5,
          sub_size=9)
    d.box(s, ML + 6.55, y + 1.65, 1.35, 0.7, "Health checks", "/healthz",
          fill=RGBColor(0xFD, 0xF2, 0xE3), line=GOLD, color=ACCENT_D, size=11.5,
          sub_size=9)
    d.box(s, ML + 8.25, y + 0.75, 1.75, 1.6, "Auto Scaling group",
          "registra y deregistra\nlos targets automáticamente",
          fill=RGBColor(0xEC, 0xF8, 0xF6), line=TEAL_D, color=TEAL_D, size=11,
          sub_size=9, lw=1.75)
    d.arrow(s, ML + 8.1, y + 1.15, ML + 8.25, y + 1.15, color=TEAL)
    d.arrow(s, ML + 8.1, y + 1.95, ML + 8.25, y + 1.95, color=TEAL)
    d.text(s, ML + 0.35, y + 2.68, 10.0, 0.35,
           "Cada Availability Zone habilitada del ALB tiene su propio nodo; "
           "todos los nodos enrutan a los mismos target groups.",
           size=10.5, color=MUTED, italic=True, space_after=0)

    d.bullets(s, ML, y + 3.3, 6.1, 2.5, [
        ("Listener: protocolo y puerto donde escucha el ALB. Cada listener "
         "tiene reglas y una acción por defecto [2][29]", 0),
        ("Regla: condición + acción. Se evalúan por prioridad ascendente; la "
         "primera que coincide gana; si ninguna coincide, actúa la regla por "
         "defecto [29]", 0),
        ("Target group: conjunto de destinos + forma de comprobar su salud. "
         "Un target group pertenece a un solo ALB [3]", 0),
        ("Target: la instancia (o IP/Lambda) registrada. Puede estar en varios "
         "target groups a la vez [3]", 0),
    ], size=12.5, bullet_color=BLUE, space_after=6)
    d.bullets(s, 7.35, y + 3.3, 5.25, 2.5, [
        ("Health check: petición periódica (por defecto HTTP GET /) que el "
         "ALB hace a cada target; solo los que pasan entran en rotación [4]", 0),
        ("Acción de ruteo: «forward to target group» es la típica; también "
         "existen redirect, fixed-response y weighted routing [29]", 0),
        ("Un target group puede tener dos algoritmos de distribución: round "
         "robin (por defecto) o least outstanding requests [2][13]", 0),
        ("Sticky sessions existen, pero en un diseño stateless es "
         "contraproducente: concentra carga y ralentiza la recuperación [23]", 0),
    ], size=12.5, bullet_color=TEAL, space_after=6)
    d.notes(s, "Diapositiva ancla de la primera mitad. Dibujar en la pizarra "
               "el recorrido de un request: listener → regla → target group → "
               "target, y de un health check: ALB → target. Señalar que los "
               "cuatro objetos están en objetos distintos del API de ELB y "
               "que el error típico es crear el target group pero no "
               "adjuntarlo a ninguna regla (target «unused/not in use»).")

    # ------------------------------------------------------------------ 12
    s, y = d.content_slide("Ejemplo simple: enrutar por ruta y por host",
                           kicker="ELB — práctica",
                           subtitle="Una API con dos servicios (API y web) detrás de un solo ALB: dos reglas, dos target groups.")
    rows = [
        ["Prioridad", "Condición", "Acción", "Target group", "Ejemplo de request"],
        ["10 (default)", "— (acción por defecto)", "forward", "tg-web:80",
         "GET / → nginx del portal"],
        ["20", "path-pattern = /api/*", "forward", "tg-api:8080",
         "GET /api/pedidos → API Python"],
        ["30", "host-header = api.miapp.ec", "forward", "tg-api:8080",
         "GET / en api.miapp.ec → API"],
        ["40", "path-pattern = /admin/*",
         "redirect HTTP→HTTPS", "—",
         "redirección a https"],
    ]
    d.table(s, ML, y, 7.35, rows, col_widths=[1.2, 2.55, 1.5, 1.75, 2.6],
            row_h=0.46, header_h=0.4, size=10.5, header_fill=INK, bold_col=0)
    d.code_block(s, ML, y + 2.72, 7.35, 2.1, [
        ("# Crear el target group de la API", RGBColor(0x9C, 0xB6, 0xD4)),
        ("TG_API=$(aws elbv2 create-target-group \\", CODE_TX),
        ("  --name tg-api --protocol HTTP --port 8080 \\", CODE_TX),
        ("  --vpc-id $VPC_ID --target-type instance \\", CODE_TX),
        ("  --health-check-path /healthz --matcher HttpCode=200 \\", CODE_TX),
        ("  --health-check-interval-seconds 15 \\", CODE_TX),
        ("  --healthy-threshold-count 2 --unhealthy-threshold-count 2 \\", CODE_TX),
        ("  --query 'TargetGroups[0].TargetGroupArn' --output text)", CODE_TX),
        ("", CODE_TX),
        ("# Regla: /api/*  →  tg-api   (prioridad 20)", RGBColor(0x9C, 0xB6, 0xD4)),
        ("aws elbv2 create-rule --listener-arn $LISTENER_ARN \\", CODE_TX),
        ("  --priority 20 --conditions Field=path-pattern,Values='/api/*' \\", CODE_TX),
        ("  --actions Type=forward,TargetGroupArn=$TG_API", CODE_TX),
    ], title="AWS CLI — el ruteo se define con dos objetos", size=10.5)
    d.card(s, 8.3, y, 4.3, 1.55, "Por qué enrutar por path",
           "Permite que un solo hostname sirva microservicios distintos sin "
           "revelar puertos internos ni poner un proxy delante. Es el patrón "
           "de «puerta única» para APIs y microservicios [6][13].",
           accent=BLUE, icon="→")
    d.card(s, 8.3, y + 1.7, 4.3, 1.55, "Condiciones disponibles (ALB)",
           "host-header · path-pattern · http-request-method · http-header · "
           "query-string · source-ip. Se pueden combinar con AND dentro de "
           "una misma regla [6].",
           accent=VIOLET, icon="ƒ")
    d.callout(s, 8.3, y + 3.4, 4.3, 1.42,
              "Ojo con la precedencia: las reglas se evalúan por número de "
              "prioridad de menor a mayor y gana la primera que cumple todas "
              "sus condiciones. Si una regla general queda con prioridad "
              "10, las reglas específicas posterior nunca se ejecutan [29].",
              label="Trampa de prioridades", accent=RED,
              fill=RGBColor(0xFE, 0xF0, 0xF0))
    d.notes(s, "Ejemplo para que copien. Recalcar: la regla «default» no puede "
               "tener condiciones y siempre se evalúa al final. Preguntar "
               "qué pasa si /api/ no coincide con /api/* (path-pattern "
               "distingue mayúsculas y el comodín debe ir al final).")
