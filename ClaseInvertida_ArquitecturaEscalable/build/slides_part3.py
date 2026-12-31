"""slides_part3.py — Políticas de escalado, integración, costos, casos y práctica (21–32)."""

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from deck_lib import (INK, BODY, MUTED, ACCENT, ACCENT_D, BLUE, BLUE_D, TEAL,
                      TEAL_D, VIOLET, RED, GOLD, WHITE, PANEL, PANEL2, LINE,
                      CODE_BG, CODE_TX, FONT, MONO, SW, SH, ML, MR, CW)


def build(d):
    # ------------------------------------------------------------------ 21
    s, y = d.content_slide("Las políticas de escalado: el menú completo",
                           kicker="Auto Scaling — políticas",
                           subtitle="Cinco formas de decidir el tamaño del grupo; la elección define qué tan elástica es la arquitectura.")
    rows = [
        ["Política", "Disparador", "Acción", "Cuándo usarla", "Complejidad"],
        ["Capacidad fija\n(sin política)", "—", "Mantiene la capacidad deseada",
         "Cargas constantes, clases, batch predecible", "Nula"],
        ["Scheduled\n(scaling programado)", "Calendario (cron / fecha-hora)",
         "Fija la capacidad desired a una hora",
         "Patrones horariosKNOWN: apertura de tienda, fin de mes, batch nocturno [10]",
         "Baja"],
        ["Simple scaling", "Una alarma de CloudWatch",
         "Añade o quita un número fijo de instancias",
         "Reacciones bruscas y poco frecuentes;控 Lento y burdo", "Media"],
        ["Step scaling", "Una alarma con umbrales y rangos",
         "Cada breach aplica un ajuste distinto (step adjustment)",
         "Picos predecibles con niveles (p. ej. +20 % CPU = +1, +40 % = +4) [10]",
         "Media-alta"],
        ["Target tracking", "Métrica de CloudWatch + valor objetivo",
         "Ajusta la capacidad para acercarse al objetivo",
         "Carga variable e impredecible: el patrón estándar y recomendado [10][16]",
         "Baja"],
        ["Predictive scaling", "Modelo de forecast sobre el histórico",
         "Lanza capacidad antes del pico previsto",
         "Series temporales con estacionalidad marcada; complementario del "
         "target tracking [9]", "Alta"],
    ]
    d.table(s, ML, y, CW, rows, col_widths=[1.85, 2.35, 2.35, 4.15, 1.2],
            row_h=0.72, header_h=0.4, size=10.5, header_fill=INK, bold_col=0)
    d.callout(s, ML, y + 4.75, CW, 0.78,
              "Recomendación de AWS: usa target tracking con una métrica que "
              "cambie de forma inversamente proporcional al tamaño del grupo "
              "(al duplicar las instancias, la métrica debe bajar ~50 %) "
              "[10][9].",
              label="Recomendación oficial", accent=ACCENT)
    d.notes(s, "No memorizar los nombres: memorizar el criterio de selección. "
               "Pregunta de examen: «el tráfico de la app es impredecible y "
               "quiero automatismo simple» → target tracking. «La carga sube "
               "todos los días a las 9 AM» → scheduled. «La CPU se dispara a "
               "niveles Known» → step scaling.")

    # ------------------------------------------------------------------ 22
    s, y = d.content_slide("Target tracking: el termostato de la capacidad",
                           kicker="Auto Scaling — target tracking",
                           subtitle="Se declara el resultado deseado; Auto Scaling crea y administra las alarmas de CloudWatch por debajo.")
    d.text(s, ML, y, 6.6, 0.35, "Cómo funciona", size=14, color=INK, bold=True,
           space_after=0)
    d.bullets(s, ML, y + 0.42, 6.6, 2.9, [
        ("Elige una métrica (predefinida o propia) y un valor objetivo: «mantén "
         "el CPU promedio del grupo en 50 %» [9][16]", 0),
        ("Auto Scaling crea las alarmas de CloudWatch correspondientes y las "
         "administra: no se crean ni editan a mano [9]", 0),
        ("Si la métrica supera el objetivo, escala hacia arriba (scale-out); "
         "si cae, escala hacia abajo (scale-in) [9]", 0),
        ("Redondea de forma conservadora: si calcula que necesita 1.5 "
         "instancias, añade 2; si quitar 0.5Instances dejaría el CPU sobre el "
         "objetivo, no escala hacia dentro todavía [9]", 0),
        ("Puede combinarse con varias políticas target tracking: se escala "
         "hacia arriba si cualquiera lo pide, y hacia abajo solo si todas lo "
         "piden [9][10]", 0),
        ("El escalado hacia dentro es siempre más gradual que el hacia "
         "fuera: se prioriza la disponibilidad sobre el ahorro [9]", 0),
    ], size=12, bullet_color=TEAL, space_after=7)
    d.text(s, ML, y + 3.5, 6.6, 0.35, "Métricas predefinidas válidas",
           size=14, color=INK, bold=True, space_after=0)
    d.table(s, ML, y + 3.92, 6.6, [
        ["Métrica", "Qué mide", "Target típico"],
        ["ASGAverageCPUUtilization", "CPU promedio del grupo", "40–60 %"],
        ["ASGAverageNetworkIn / Out", "Bytes por red del grupo", "según app"],
        ["ALBRequestCountPerTarget", "Requests del ALB por target (requiere "
         "ResourceLabel) [9]", "p. ej. 500 req/min"],
        ["Métrica propia (custom)", "La que publique la app en CloudWatch o "
         "en un namespace personalizado", "según negocio"],
    ], col_widths=[2.5, 3.0, 1.9], row_h=0.42, header_h=0.38, size=10.5,
        header_fill=INK, bold_col=0)
    d.rect(s, 7.85, y, 4.75, 2.55, fill=PANEL)
    d.text(s, 8.1, y + 0.18, 4.25, 0.3, "Ejemplo mental: CPU objetivo 50 %",
           size=13, color=INK, bold=True, space_after=0)
    rowsx = [
        ("Instancias", "CPU promedio", "Acción"),
        ("2", "50 %", "en el objetivo"),
        ("2", "78 %", "scale-out → 4"),
        ("4", "62 %", "scale-out → 5"),
        ("5", "41 %", "scale-in → 4"),
        ("4", "52 %", "en el objetivo"),
    ]
    yy = y + 0.6
    for i, (a, b, c) in enumerate(rowsx):
        bg = INK if i == 0 else (WHITE if i % 2 else PANEL2)
        fg = WHITE if i == 0 else BODY
        d.rect(s, 8.1, yy, 4.25, 0.29, fill=bg)
        d.text(s, 8.2, yy + 0.045, 0.9, 0.22, a, size=10, color=fg,
               bold=(i == 0), space_after=0)
        d.text(s, 9.3, yy + 0.045, 1.3, 0.22, b, size=10, color=fg,
               bold=(i == 0), space_after=0)
        d.text(s, 10.7, yy + 0.045, 1.55, 0.22, c, size=10,
               color=ACCENT if (i == 2 or i == 3) else fg, bold=(i > 0 and i < 5),
               space_after=0)
        yy += 0.3
    d.callout(s, 7.85, y + 2.72, 4.75, 1.55,
              "Métricas que NO sirven para target tracking: el RequestCount "
              "total del balanceador (no baja cuando crece el grupo) ni el "
              "Latency (no es proporcional) ni el número de mensajes visibles "
              "en SQS tal cual. Para SQS se usa una métrica custom: mensajes "
              "pendientes ÷ instancias [9].",
              label="Errores de métrica", accent=RED,
              fill=RGBColor(0xFE, 0xF0, 0xF0), size=11.5)
    d.callout(s, 7.85, y + 4.42, 4.75, 1.25,
              "Para usar ALBRequestCountPerTarget hay que indicar el "
              "ResourceLabel del target group: app/nombre-alb/id/targetgroup/"
              "nombre-tg/id [9].",
              label="Detalle práctico", accent=BLUE,
              fill=RGBColor(0xEF, 0xF4, 0xFE), size=11.5)
    d.notes(s, "La analogía del termostato es la que mejor se recuerda: se "
               "fija 50 % de CPU y el sistema se encarga. Ahora el matiz "
               "importante: la métrica debe ser inversamente proporcional al "
               "tamaño del grupo. Por eso RequestCount (total) no sirve y "
               "RequestCountPerTarget sí. Este es el concepto que más se "
               "pierde en las evaluaciones.")

    # ------------------------------------------------------------------ 23
    s, y = d.content_slide("Configurar el escalado completo (AWS CLI y Terraform)",
                           kicker="Auto Scaling — práctica",
                           subtitle="Del Launch Template a la política activa sobre un ALB existente.")
    d.code_block(s, ML, y, 7.35, 4.9, [
        ("# 1) Política target tracking sobre CPU (50 %)", RGBColor(0x9C, 0xB6, 0xD4)),
        ("cat > tt-cpu.json <<'EOF'", CODE_TX),
        ('{"TargetValue": 50.0,', CODE_TX),
        (' "PredefinedMetricSpecification":', CODE_TX),
        ('   {"PredefinedMetricType": "ASGAverageCPUUtilization"},', CODE_TX),
        (' "ScaleOutCooldown": 60, "ScaleInCooldown": 300}', CODE_TX),
        ("EOF", CODE_TX),
        ("aws autoscaling put-scaling-policy \\", CODE_TX),
        ("  --auto-scaling-group-name asg-web \\", CODE_TX),
        ("  --policy-name cpu50 --policy-type TargetTrackingScaling \\", CODE_TX),
        ("  --target-tracking-configuration file://tt-cpu.json", CODE_TX),
        ("", CODE_TX),
        ("# 2) Política por requests del ALB (más precisa para web)", RGBColor(0x9C, 0xB6, 0xD4)),
        ("aws autoscaling put-scaling-policy \\", CODE_TX),
        ("  --auto-scaling-group-name asg-web \\", CODE_TX),
        ("  --policy-name rps-alb --policy-type TargetTrackingScaling \\", CODE_TX),
        ("  --target-tracking-configuration '{", CODE_TX),
        ('   "PredefinedMetricSpecification": {', CODE_TX),
        ('     "PredefinedMetricType": "ALBRequestCountPerTarget",', CODE_TX),
        ('     "ResourceLabel": "app/alb-web/50dc6c49/targetgroup/tg-web/73e2"},', CODE_TX),
        ('   "TargetValue": 800.0,', CODE_TX),
        ('   "ScaleOutCooldown": 60, "ScaleInCooldown": 300}\'', CODE_TX),
        ("", CODE_TX),
        ("# 3) Ver el estado del grupo y su historial de eventos", RGBColor(0x9C, 0xB6, 0xD4)),
        ("aws autoscaling describe-auto-scaling-groups \\", CODE_TX),
        ("  --auto-scaling-group-names asg-web", CODE_TX),
        ("aws autoscaling describe-scaling-activities \\", CODE_TX),
        ("  --auto-scaling-group-name asg-web --max-items 10", CODE_TX),
    ], title="AWS CLI — políticas y observabilidad del escalado", size=9.5)
    d.code_block(s, 8.3, y, 4.3, 2.85, [
        ("resource \"aws_lb\" \"alb\" {", RGBColor(0x9C, 0xB6, 0xD4)),
        ('  name               = "alb-web"', CODE_TX),
        ('  load_balancer_type = "application"', CODE_TX),
        ('  subnets            = [aws_subnet.a.id, aws_subnet.b.id]', CODE_TX),
        ('  security_groups    = [aws_security_group.alb.id]', CODE_TX),
        ("}", CODE_TX),
        ("", CODE_TX),
        ("resource \"aws_autoscaling_group\" \"web\" {", RGBColor(0x9C, 0xB6, 0xD4)),
        ('  name             = "asg-web"', CODE_TX),
        ('  min_size         = 2', CODE_TX),
        ('  max_size         = 8', CODE_TX),
        ('  desired_capacity = 2', CODE_TX),
        ('  vpc_zone_identifier = [aws_subnet.a.id, aws_subnet.b.id]', CODE_TX),
        ('  target_group_arns = [aws_lb_target_group.web.arn]', CODE_TX),
        ("}", CODE_TX),
    ], title="Terraform — esqueleto equivalente", size=9.5)
    d.callout(s, 8.3, y + 3.0, 4.3, 1.9,
              "En Terraform, la política target tracking se declara con "
              "aws_autoscaling_policy y type = \"TargetTrackingScaling\". La "
              "referencia oficial de los recursos está en el registro de "
              "Terraform [33][35][36].",
              label="Equivalencia IaC", accent=VIOLET,
              fill=RGBColor(0xF5, 0xF0, 0xFE), size=11.5)
    d.notes(s, "No leer todo el código: señalar las cuatro líneas que "
               "importan (min/max/desired, target_group_arns, la política con "
               "TargetValue y el ResourceLabel). El ResourceLabel se obtiene "
               "con describe-target-groups o describe-load-balancers. "
               "Recordar que el CLI de autoscaling también expone "
               "set-desired-capacity para escalar a mano en una emergencia.")

    # ------------------------------------------------------------------ 24
    s, y = d.content_slide("ALB + Auto Scaling: el circuito cerrado",
                           kicker="Integración",
                           subtitle="Por qué la pareja funciona: cada componente resuelve el problema que el otro no puede.")
    # diagrama circuito
    d.rect(s, ML, y, 7.9, 3.5, fill=PANEL)
    d.box(s, ML + 0.35, y + 0.35, 1.5, 0.72, "Clientes", "tráfico entrante",
          fill=WHITE, line=LINE, color=INK, size=12, sub_size=9)
    d.arrow(s, ML + 1.9, y + 0.71, ML + 2.35, y + 0.71, color=BLUE, lw=2)
    d.box(s, ML + 2.4, y + 0.35, 1.5, 0.72, "ALB", "health checks",
          fill=RGBColor(0xEF, 0xF4, 0xFE), line=BLUE, color=BLUE_D, size=13,
          sub_size=9)
    d.arrow(s, ML + 3.95, y + 0.71, ML + 4.4, y + 0.71, color=TEAL, lw=2)
    d.box(s, ML + 4.45, y + 0.35, 1.7, 0.72, "Auto Scaling group", "ASG",
          fill=RGBColor(0xEC, 0xF8, 0xF6), line=TEAL, color=TEAL_D, size=12,
          sub_size=9)
    d.box(s, ML + 2.4, y + 1.4, 1.5, 0.72, "CloudWatch", "métricas + alarmas",
          fill=RGBColor(0xFD, 0xF2, 0xE3), line=GOLD, color=ACCENT_D, size=12,
          sub_size=9)
    d.box(s, ML + 4.45, y + 1.4, 1.7, 0.72, "Target group", "registro auto.",
          fill=RGBColor(0xEF, 0xF4, 0xFE), line=BLUE, color=BLUE_D, size=12,
          sub_size=9)
    d.arrow(s, ML + 3.4, y + 1.4, ML + 3.4, y + 1.12, color=GOLD)
    d.arrow(s, ML + 4.0, y + 1.76, ML + 4.42, y + 1.76, color=BLUE, dash=None)
    d.arrow(s, ML + 6.2, y + 1.4, ML + 6.2, y + 1.12, color=BLUE)
    d.text(s, ML + 0.35, y + 2.35, 7.1, 0.95,
           "1) CloudWatch mide el ALB y las instancias  ·  2) la política "
           "evalúa la métrica  ·  3) el ASG lanza o termina instancias  ·  "
           "4) el ASG las registra o deregistra del target group  ·  5) el "
           "ALB solo enruta tráfico a las que pasan el health check.",
           size=11, color=BODY, line_spacing=1.2, space_after=0)
    d.text(s, 8.35, y, 4.25, 0.35, "Qué aporta cada uno", size=14,
           color=INK, bold=True, space_after=0)
    d.card(s, 8.35, y + 0.42, 4.25, 1.45, "ELB aporta",
           ["Un punto de entrada estable.",
            "Reparto del tráfico entre las instancias.",
            "La verdad sobre la salud de cada nodo.",
            "Terminación TLS y filtrado."], accent=BLUE, icon="L", body_size=11)
    d.card(s, 8.35, y + 2.0, 4.25, 1.5, "Auto Scaling aporta",
           ["El número correcto de instancias.",
            "Reemplazo automático de instancias fallidas.",
            "Crecimiento y reducción por métrica.",
            "Registro/deregistro automático en el ALB."], accent=TEAL,
           icon="A", body_size=11)
    d.callout(s, ML, y + 3.7, 7.9, 1.2,
              "Dato clave para la evaluación: CloudWatch es el intermediario "
              "obligatorio. El ALB publica métricas como RequestCount, "
              "TargetResponseTime, HTTPCode_Target_5XX_Count y "
              "HealthyHostCount; el ASG las consume para decidir [9][31].",
              label="El rol de CloudWatch", accent=GOLD)
    d.notes(s, "Esta es la diapositiva que resume la unidad. Si el estudiante "
               "puede explicar el ciclo 1–5 en voz alta, entendió la "
               "arquitectura. Enfatizar: sin CloudWatch no hay escalado "
               "automático; sin ALB no hay reparto ni salud; sin ASG no hay "
               "capacidad elástica.")

    # ------------------------------------------------------------------ 25
    s, y = d.content_slide("Del pico al incidente: cinco fallos reales y su causa",
                           kicker="Casos de estudio",
                           subtitle="Errores frecuentes observados en laboratorios y en producción, con su diagnóstico.")
    cases = [
        ("503 Service Unavailable con la app sana",
         "El health check falla: SG del target no permite el tráfico del SG "
         "del ALB, o el path está mal (/health en vez de /healthz). El ALB "
         "marca todo unhealthy y hace fail-open [4][23].",
         "aws elbv2 describe-target-health --target-group-arn $TG → leer el "
         "reason code", RED),
        ("Ciclo infinito de reemplazo de instancias",
         "El grace period es menor que el tiempo de arranque de la app: la "
         "instancia es declarada unhealthy antes de estar lista y se "
         "reemplaza otra vez [11].",
         "--health-check-grace-period 300 y health check con warm-up lento",
         GOLD),
        ("El grupo escala pero el servicio no mejora",
         "La métrica no es proporcional al tamaño del grupo (p. ej. "
         "RequestCount total del ALB) o el cuello de botella está en la base "
         "de datos, no en las instancias [9].",
         "Cambiar a ALBRequestCountPerTarget y perfilar la base de datos",
         VIOLET),
        ("Oscilación: crece y encoge cada 5 minutos",
         "Cooldown corto, thresholds agresivos o health check inestable; la "
         "instancia entra y sale de rotación continuamente [9][23].",
         "ScaleInCooldown 300 s, healthy threshold 3, revisar el endpoint de "
         "salud", ACCENT),
        ("Costo disparado sin cambio de tráfico",
         "Métrica mal elegida (por ejemplo, una métrica custom que crece con "
         "el tráfico) o un mínimo (min size) demasiado alto; el ALB cobra "
         "además por cada LCU consumido [20].",
         "Revisar min size, política activa y el desglose de LCU en la "
         "facturación", TEAL),
    ]
    yy = y
    for t, desc, fix, col in cases:
        d.rect(s, ML, yy, CW, 0.92, fill=WHITE, line=LINE, lw=0.75)
        d.rect(s, ML, yy, 0.065, 0.92, fill=col)
        d.text(s, ML + 0.25, yy + 0.12, 3.1, 0.5, t, size=12.5, color=INK,
               bold=True, line_spacing=1.08, space_after=0)
        d.text(s, ML + 3.55, yy + 0.1, 5.05, 0.75, desc, size=10.5,
               color=BODY, line_spacing=1.12, space_after=0)
        d.text(s, ML + 8.8, yy + 0.13, 0.95, 0.25, "Diagnóstico / fix",
               size=9, color=col, bold=True, caps=True, space_after=0)
        d.text(s, ML + 8.8, yy + 0.38, 3.0, 0.5, fix, size=10.5, color=BODY,
               line_spacing=1.1, space_after=0)
        yy += 1.0
    d.notes(s, "Pedir a los grupos que propongan su propio caso antes de "
               "revelar la solución. Estos cinco casos cubren el 90 % de los "
               "problemas reportados en el laboratorio de la unidad.")

    # ------------------------------------------------------------------ 26
    s, y = d.content_slide("Costo de la arquitectura escalable",
                           kicker="Costos",
                           subtitle="Elasticidad no significa gratis: cambia la forma de la factura, no su existencia.")
    d.text(s, ML, y, 6.2, 0.35, "Componentes de la factura", size=14,
           color=INK, bold=True, space_after=0)
    d.table(s, ML, y + 0.42, 6.2, [
        ["Concepto", "Cómo se cobra", "Referencia"],
        ["ALB (Application)", "USD por hora o fracción de hora + LCU por "
         "minuto (procesamiento, flujos, computación) [20]", "$0.0225/ALB-h + "
         "$0.008/LCU (us-east-1)"],
        ["NLB / GWLB", "Por hora + NLCU / GLCU [20]", "Ver página de precios"],
        ["Instancias EC2", "Por hora (o por segundo con inst Spot), según "
         "tipo de instancia [20]", "Precio de EC2 on-demand"],
        ["Transferencia de datos", "Se cobra aparte del LB y de la instancia "
         "[20]", "Precios de EC2 data transfer"],
        ["IPv4 público", "Tarifa por dirección IPv4 pública consumida [20]",
         "Precios de VPC"],
        ["Auto Scaling group", "Sin tarifa propia: se paga el recurso "
         "escalado [20]", "—"],
    ], col_widths=[1.6, 3.5, 1.7], row_h=0.58, header_h=0.38, size=10,
        header_fill=INK, bold_col=0)
    d.callout(s, ML, y + 4.05, 6.2, 1.15,
              "Free Tier: 750 horas ALB/CLB compartidas al mes, 15 GB de "
              "procesamiento CLB y 15 LCU de ALB; desde el 15 de julio de 2025 "
              "los clientes nuevos reciben hasta USD 200 en créditos [20].",
              label="Free Tier", accent=BLUE,
              fill=RGBColor(0xEF, 0xF4, 0xFE), size=11)
    d.text(s, 7.15, y, 5.45, 0.35, "Ejemplo comparativo (USD/mes)",
           size=14, color=INK, bold=True, space_after=0)
    d.table(s, 7.15, y + 0.42, 5.45, [
        ["", "Opción A: fija", "Opción B: elástica"],
        ["Instancias (t3.medium)", "8 × 74 = 592", "promedio 3 × 74 = 222"],
        ["ALB (hora + LCU)", "≈ 17 + LCU", "≈ 17 + LCU"],
        ["Total mensual", "≈ 609 + LCU", "≈ 239 + LCU"],
        ["Capacidad en el pico", "8 (sobra 5)", "8 (justo)"],
        ["Riesgo de outage", "Bajo", "Medio si la política es tardía"],
    ], col_widths=[2.0, 1.75, 1.75], row_h=0.46, header_h=0.38, size=10.5,
        header_fill=INK, bold_col=0)
    d.card(s, 7.15, y + 3.4, 2.6, 1.8, "Ventaja",
           "Se paga por lo que se usa: en el valle se ahorra casi el 60 % del "
           "costo de cómputo.", accent=TEAL, icon="↓", body_size=11)
    d.card(s, 9.95, y + 3.4, 2.65, 1.8, "Riesgo",
           "Si el escalado llega tarde, se pierden requests: el costo de un "
           "outage supera el ahorro.", accent=RED, icon="!", body_size=11)
    d.callout(s, 7.15, y + 5.35, 5.45, 0.0, "", accent=None, fill=PANEL)
    d.notes(s, "Los precios cited corresponden a us-east-1 en la página "
               "consultada [20]; verificar en la página oficial antes de "
               "entregar el trabajo, porque cambian por región. El mensaje "
               "pedagógico: la elasticidad cambia la factura de «constante y "
               "alta» a «variable y alineada a la demanda», pero introduce "
               "riesgo de saturación si la política no reacciona a tiempo.")

    # ------------------------------------------------------------------ 27
    s, y = d.content_slide("Caso completo: tienda online con pico de Black Friday",
                           kicker="Caso de estudio",
                           subtitle="Arquitectura propuesta, decisiones justificadas y comportamiento esperado en el pico.")
    # diagrama
    d.rect(s, ML, y, 7.55, 3.05, fill=PANEL)
    d.box(s, ML + 0.3, y + 0.35, 1.15, 0.6, "Route 53", "DNS + health",
          fill=WHITE, line=LINE, color=INK, size=10.5, sub_size=8.5)
    d.arrow(s, ML + 1.48, y + 0.65, ML + 1.85, y + 0.65, color=BLUE, lw=1.75)
    d.box(s, ML + 1.9, y + 0.35, 1.3, 0.6, "ALB", "HTTPS + WAF",
          fill=RGBColor(0xEF, 0xF4, 0xFE), line=BLUE, color=BLUE_D, size=11,
          sub_size=8.5)
    d.arrow(s, ML + 3.23, y + 0.65, ML + 3.6, y + 0.65, color=TEAL, lw=1.75)
    d.box(s, ML + 3.65, y + 0.35, 1.7, 0.6, "ASG api", "2–12 instances",
          fill=RGBColor(0xEC, 0xF8, 0xF6), line=TEAL, color=TEAL_D, size=11,
          sub_size=8.5)
    d.box(s, ML + 3.65, y + 1.1, 1.7, 0.6, "ASG web", "2–6 instances",
          fill=RGBColor(0xEC, 0xF8, 0xF6), line=TEAL, color=TEAL_D, size=11,
          sub_size=8.5)
    d.box(s, ML + 5.6, y + 0.35, 1.7, 0.6, "Aurora", "multi-AZ + réplicas",
          fill=RGBColor(0xFD, 0xF2, 0xE3), line=GOLD, color=ACCENT_D, size=11,
          sub_size=8.5)
    d.box(s, ML + 5.6, y + 1.1, 1.7, 0.6, "S3 + CloudFront", "estáticos + CDN",
          fill=WHITE, line=LINE, color=INK, size=11, sub_size=8.5)
    d.arrow(s, ML + 5.38, y + 0.65, ML + 5.57, y + 0.65, color=GOLD)
    d.arrow(s, ML + 5.38, y + 1.4, ML + 5.57, y + 1.4, color=MUTED)
    d.text(s, ML + 0.3, y + 1.95, 7.0, 0.95,
           "Los grupos escalan de forma independiente: «api» reacciona a "
           "requests por target (ALBRequestCountPerTarget) y «web» a CPU. "
           "El contenido estático sale de S3 por CloudFront, así que no "
           "consume capacidad del ALB.",
           size=11, color=BODY, line_spacing=1.18, space_after=0)
    d.text(s, 8.1, y, 4.5, 0.35, "Decisiones y justificación", size=14,
           color=INK, bold=True, space_after=0)
    rows = [
        ["Decisión", "Justificación"],
        ["ASG api: min 4, max 12", "Reserva capacidad para el pico; nunca "
         "bajo de 4 para absorber tráfico de la campaña publicitaria"],
        ["Métrica: ALBRequestCountPerTarget", "Mide la demanda real de HTTP, "
         "no el uso de CPU: una API I/O-bound no sube su CPU [9]"],
        ["ScaleOut 60 s / ScaleIn 300 s", "Respuesta rápida al pico, "
         "reducción Conservative para evitar oscilación [9]"],
        ["Albán health check /api/health cada 15 s", "Detecta la caída en ~30 "
         "s y libera la capacidad antes del incidente"],
        ["Aurora con réplicas de lectura", "El tráfico de consultas del "
         "catálogo no compite con las escrituras de pedidos"],
        ["CloudFront para estáticos", "Saca el tráfico de imágenes del ALB: "
         "el pico real es el de la API"],
    ]
    d.table(s, 8.1, y + 0.42, 4.5, rows, col_widths=[1.95, 2.55], row_h=0.62,
            header_h=0.38, size=9.5, header_fill=INK, bold_col=0)
    d.callout(s, ML, y + 3.25, 7.55, 1.9,
              "Comportamiento esperado: 09:00 el tráfico sube 8×; el ALB "
              "publica RequestCountPerTarget, la política pide capacidad, el "
              "ASG lanza 6 instancias, el ALB las registra, pasan el health "
              "check y entran en rotación en ~3–4 minutos. A las 23:00 el "
              "tráfico cae y el ASG termina instancias una a una, drenando "
              "las conexiones abiertas [11][12].",
              label="Simulación del pico", accent=ACCENT, size=11.5)
    d.notes(s, "Caso para discutir en grupos: ¿qué pasa si Aurora se "
               "saturara? Respuesta: el ALB seguiría repartiendo tráfico "
               "pero todas las instancias esperarían la base de datos; el "
               "escalado horizontal no arregla un cuello de botella "
               "centralizado. Esa es la lección: escalar horizontalmente solo "
               "funciona si los cuellos de botella están en la capa de "
               "aplicación.")

    # ------------------------------------------------------------------ 28
    s, y = d.content_slide("Errores conceptuales frecuentes",
                           kicker="Errores a evitar",
                           subtitle="Confusiones que se repiten en las evaluaciones y que conviene desarmar antes.")
    pairs = [
        ("«El ALB es un DNS round robin»",
         "Un balanceador L7 entiende la petición (host, ruta, headers), "
         "termina TLS y comprueba la salud de cada nodo. El DNS solo "
         "resuelve nombres [1][2]."),
        ("«Auto Scaling es más powerful»",
         "Auto Scaling decide el número de instancias; el ALB decide a cuál "
         "va cada petición. Son responsabilidades distintas [11]."),
        ("«Si hay ALB no necesito Auto Scaling»",
         "El ALB reparte entre las instancias que hay, pero no crea ni "
         "destruye capacidad: sin ASG, un pico se traduce en 503 [28]."),
        ("«Con ASG no necesito health checks»",
         "El ASG necesita una señal de salud. Con --health-check-type ELB "
         "usa la del balanceador; sin ella, la instancia «viva» pero inútil "
         "sigue recibiendo tráfico [11]."),
        ("«Escalar verticalmente es más simple»",
         "Es más simple de implementar, pero tiene techo, implica downtime y "
         "no mejora la tolerancia a fallos [21][24]."),
        ("«El escalado es gratis»",
         "El ASG no tiene tarifa, pero las instancias, el balanceador, las "
         "transferencias y las IPv4 sí se cobran [20]."),
        ("«Sticky sessions es la solución al estado»",
         "Con sticky sessions el estado sigue en memoria y el escalado "
         "horizontal deja de funcionar bien: lo correcto es externalizar el "
         "estado [17][23]."),
        ("«Subir el min size es gratis»",
         "Cada instancia adicional se paga todas las horas; el min size es "
         "una decisión de costo y de disponibilidad [7][20]."),
    ]
    yy = y
    for i, (mito, real) in enumerate(pairs):
        col_x = ML if i % 2 == 0 else ML + 6.0
        row_y = yy if i % 2 == 0 else yy
        if i % 2 == 0 and i > 0:
            yy += 1.28
        d.rect(s, col_x, row_y, 5.75, 1.16, fill=WHITE, line=LINE, lw=0.75)
        d.rect(s, col_x, row_y, 0.06, 1.16, fill=RED)
        d.text(s, col_x + 0.22, row_y + 0.11, 5.35, 0.3, mito, size=11.5,
               color=RED, bold=True, line_spacing=1.05, space_after=0)
        d.text(s, col_x + 0.22, row_y + 0.45, 5.35, 0.62, real, size=10.5,
               color=BODY, line_spacing=1.12, space_after=0)
    d.notes(s, "Leer cada mito y pedir al grupo el «real». Si alguien "
               "responde rápido, esa diapositiva se puede comprimir. Sirve "
               "como lista de verificación del cuestionario final.")

    # ------------------------------------------------------------------ 29
    s, y = d.content_slide("Laboratorio guiado: construir el circuito en una hora",
                           kicker="Práctica",
                           subtitle="Objetivo: una aplicación Node.js stateless detrás de un ALB, con un Auto Scaling group que responde a la demanda.")
    steps = [
        ("1 · Preparar (10 min)",
         "Crear la app Express con endpoint /healthz, Dockerfile y una AMI o "
         "launch template. Verificar que /healthz devuelve 200 sin tocar la "
         "base de datos."),
        ("2 · Red y seguridad (15 min)",
         "VPC con dos subnets en AZ distintas; SG del ALB (inbound 80/443) y "
         "SG de las instancias (inbound desde el SG del ALB en 8080 y 8080 "
         "para el health check)."),
        ("3 · ALB (15 min)",
         "Target group tg-api (HTTP:8080, health check /healthz, matcher 200), "
         "listener HTTPS, regla /api/* → tg-api. Verificar que los targets "
         "pasan a healthy."),
        ("4 · Auto Scaling (15 min)",
         "Launch template con la AMI; ASG con min 2, max 6, desired 2, "
         "subnets en ambas AZ y --target-group-arns. Verificar que las "
         "instancias se registran solas."),
        ("5 · Política y prueba (10 min)",
         "Política target tracking con ALBRequestCountPerTarget (o CPU al 50 %) "
         "y luego una carga con hey o ab para ver el grupo crecer y volver a "
         "su tamaño."),
    ]
    cw = (CW - 4 * 0.2) / 5
    for i, (t, desc) in enumerate(steps):
        x = ML + i * (cw + 0.2)
        d.card(s, x, y, cw, 2.35, t, desc, accent=ACCENT if i % 2 == 0 else BLUE,
               title_size=12.5, body_size=10.5)
    d.text(s, ML, y + 2.6, 6.5, 0.35, "Entregables del laboratorio",
           size=14, color=INK, bold=True, space_after=0)
    d.bullets(s, ML, y + 3.02, 6.5, 1.8, [
        ("Capturas del ALB en healthy y del ASG con desired capacity "
         "cambiante [11]", 0),
        ("Salida de describe-scaling-activities mostrando al menos un "
         "scale-out y un scale-in [10]", 0),
        ("Explicación de por qué eligió esa métrica y qué pasaría con la otra "
         "[9]", 0),
        ("Script de limpieza (delete) para no dejar recursos cobrando [20]", 0),
    ], size=11.5, bullet_color=TEAL, space_after=6)
    d.code_block(s, 7.5, y + 2.6, 5.1, 2.25, [
        ("# Carga de prueba (hitting the ALB, no la instancia)", RGBColor(0x9C, 0xB6, 0xD4)),
        ("hey -z 5m -c 50 -q 0 http://$ALB_DNS/api/healthz", CODE_TX),
        ("", CODE_TX),
        ("# Observar el grupo mientras corre la carga", RGBColor(0x9C, 0xB6, 0xD4)),
        ("watch -n 5 'aws autoscaling describe-auto-scaling-groups \\", CODE_TX),
        ("  --auto-scaling-group-names asg-api \\", CODE_TX),
        ("  --query \\"AutoScalingGroups[0].{Desired:DesiredCapacity,", CODE_TX),
        ("  Actual:Instances[].[InstanceId]}\\" --output table'", CODE_TX),
        ("", CODE_TX),
        ("# Limpieza (¡no olvidar!)", RGBColor(0x9C, 0xB6, 0xD4)),
        ("aws autoscaling delete-auto-scaling-group --auto-scaling-group-name asg-api", CODE_TX),
        ("aws elbv2 delete-load-balancer --load-balancer-arn $ALB_ARN", CODE_TX),
    ], title="Comandos clave del laboratorio", size=9.5)
    d.notes(s, "El laboratorio se hace en parejas. El docente circula y "
               "evalúa con la rúbrica: (a) el ALB enruta y los targets están "
               "healthy; (b) el ASG registra automáticamente; (c) la política "
               "dispara y se ve el scale-out; (d) el estudiante sabe explicar "
               "su métrica. Reclamar los recursos de prueba al final: dejar "
               "instancias encendidas cuesta dinero.")

    # ------------------------------------------------------------------ 30
    s, y = d.content_slide("Cuestionario de comprobación",
                           kicker="Evaluación",
                           subtitle="Ocho preguntas de opción múltiple para el quiz de salida; se responden en 10 minutos.")
    qs = [
        ("1", "¿Qué componente decide a qué instancia va cada petición?",
         "a) Auto Scaling  b) CloudWatch  c) ELB  d) Route 53"),
        ("2", "Un target group con todos sus targets unhealthy hace que el ALB…",
         "a) devuelva 503  b) enrute a todos (fail open)  c) apague el listener  "
         "d) escale el ASG"),
        ("3", "La métrica que SÍ sirve para target tracking es…",
         "a) RequestCount total  b) Latency  c) ALBRequestCountPerTarget  "
         "d) número de mensajes SQS"),
        ("4", "Min size = 0 y max size = 10 implica que…",
         "a) nunca habrá instancias  b) el grupo puede llegar a cero  "
         "c) la capacidad desired siempre es 10  d) el ASG cobra tarifa"),
        ("5", "El ciclo de vida de una instancia que sale del grupo incluye…",
         "a) InService → draining → Terminating  b) Pending → healthy → "
         "up  c) draining → healthy → scale-in  d) none"),
        ("6", "¿Qué causa el error «Target.Timeout» en un health check?",
         "a) la app devuelve 404  b) no hay respuesta a tiempo (SG o app "
         "colgada)  c) el TG no está en uso  d) certificado expirado"),
        ("7", "Auto Scaling registra y deregistra instancias del ALB…",
         "a) manualmente  b) automáticamente si el ASG referencia el target "
         "group  c) nunca  d) solo con lifecycle hooks"),
        ("8", "CloudWatch es indispensable para el escalado automático porque…",
         "a) guarda los logs  b) es la fuente de las métricas que evalúa la "
         "política  c) reemplaza al ALB  d) define el min size"),
    ]
    yy = y
    for i, (n, q, o) in enumerate(qs):
        col_x = ML if i % 2 == 0 else ML + 6.0
        if i % 2 == 0 and i > 0:
            yy += 1.02
        d.rect(s, col_x, yy, 5.75, 0.92, fill=PANEL, line=LINE, lw=0.6)
        d.rect(s, col_x, yy, 0.42, 0.92, fill=INK)
        d.text(s, col_x, yy + 0.28, 0.42, 0.3, n, size=13, color=WHITE,
               bold=True, align=PP_ALIGN.CENTER, space_after=0)
        d.text(s, col_x + 0.58, yy + 0.11, 5.0, 0.42, q, size=11,
               color=INK, bold=True, line_spacing=1.05, space_after=0)
        d.text(s, col_x + 0.58, yy + 0.56, 5.0, 0.3, o, size=10,
               color=BODY, space_after=0)
    d.callout(s, ML, y + 4.15, CW, 0.75,
              "Clave de respuestas (para el docente): 1-c, 2-b, 3-c, 4-b, "
              "5-a, 6-b, 7-b, 8-b. Cada respuesta incorrecta debe explicarse "
              "con la referencia AWS correspondiente.",
              label="Gabarito", accent=MUTED, fill=PANEL2, size=11)
    d.notes(s, "Aplicar como quiz de salida (10 min). Las preguntas 2, 3 y 6 "
               "son las que más discriminan: fallarlas señala que el "
               "concepto central no quedó. Los resultados anonymizados alimentan "
               "la retroalimentación de la siguiente sesión.")

    # ------------------------------------------------------------------ 31
    s, y = d.content_slide("Checklist final de diseño",
                           kicker="Síntesis",
                           subtitle="Diez preguntas que un arquitecto debe poder responder antes de llamar «escalable» a una aplicación.")
    items = [
        ("¿La aplicación es stateless?", "El estado vive fuera (RDS, "
         "DynamoDB, ElastiCache, S3) [17]"),
        ("¿Hay un único punto de entrada?", "Route 53 + ALB; las instancias no "
         "se exponen al público [1]"),
        ("¿El ALB está en al menos dos AZ?", "Con al menos un target healthy "
         "en cada una [5][14]"),
        ("¿El health check es barato y representativo?", "Ruta dedicada, "
         "thresholds coherentes con el tiempo de arranque [4][23]"),
        ("¿La cadena de security groups está completa?", "El SG de las "
         "instancias acepta al SG del ALB en app y health check [23]"),
        ("¿El ASG tiene min, max y desired razonados?", "Min = disponibilidad "
         "mínima; max = freno de costo [7]"),
        ("¿La métrica de escalado es proporcional al grupo?", "Target tracking "
         "con una métrica válida [9][10]"),
        ("¿Hay cooldown y grace period definidos?", "ScaleIn 300 s, "
         "grace 300 s: evitar oscilación y reemplazo en bucle [11][23]"),
        ("¿El scale-in drena el tráfico?", "Deregistration delay suficiente "
         "para las peticiones en vuelo [12][23]"),
        ("¿El costo variable está estimado?", "LCU del ALB + horas de "
         "instancia + transferencia [20]"),
    ]
    cw = (CW - 0.35) / 2
    for i, (q, a) in enumerate(items):
        x = ML + (i % 2) * (cw + 0.35)
        yy = y + (i // 2) * 0.86
        d.rect(s, x, yy, cw, 0.76, fill=WHITE, line=LINE, lw=0.7)
        d.rect(s, x, yy, 0.05, 0.76, fill=TEAL if i % 2 == 0 else BLUE)
        d.text(s, x + 0.2, yy + 0.1, 0.28, 0.3, "✓", size=13, color=TEAL,
               bold=True, space_after=0)
        d.text(s, x + 0.52, yy + 0.08, cw - 0.75, 0.3, q, size=11.5,
               color=INK, bold=True, line_spacing=1.05, space_after=0)
        d.text(s, x + 0.52, yy + 0.4, cw - 0.75, 0.3, a, size=10, color=MUTED,
               space_after=0)
    d.notes(s, "Usar como rúbrica del trabajo final: el diagrama de "
               "arquitectura del proyecto debe permitir responder las diez "
               "preguntas. Si alguna queda sin respuesta, hay trabajo por "
               "hacer antes de la siguiente unidad.")

    # ------------------------------------------------------------------ 32
    s, y = d.content_slide("Referencias",
                           kicker="Fuentes",
                           subtitle="Documentación oficial de AWS, AWS Well-Architected Framework y literatura académica. Los números entre corchetes citan estas fuentes.")
    refs = [
        ("1", "AWS Docs — What is Elastic Load Balancing?",
         "docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html"),
        ("2", "AWS Docs — What is an Application Load Balancer?",
         "docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html"),
        ("3", "AWS Docs — Target groups for Application Load Balancers",
         "docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html"),
        ("4", "AWS Docs — Target group health checks",
         "docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html"),
        ("5", "AWS Docs — How Elastic Load Balancing works",
         "docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html"),
        ("6", "AWS Docs — ALB rule condition types",
         "docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-condition-types.html"),
        ("7", "AWS Docs — What is Amazon EC2 Auto Scaling?",
         "docs.aws.amazon.com/autoscaling/ec2/userguide/what-is-auto-scaling.html"),
        ("8", "AWS Docs — Create an Auto Scaling group using a launch template",
         "docs.aws.amazon.com/autoscaling/ec2/userguide/create-asg-launch-template.html"),
        ("9", "AWS Docs — Target tracking scaling policies",
         "docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html"),
        ("10", "AWS Docs — Dynamic scaling for Amazon EC2 Auto Scaling",
         "docs.aws.amazon.com/autoscaling/ec2/userguide/as-scale-based-on-demand.html"),
        ("11", "AWS Docs — Use Elastic Load Balancing with your Auto Scaling group",
         "docs.aws.amazon.com/autoscaling/ec2/userguide/autoscaling-load-balancer.html"),
        ("12", "AWS Docs — Amazon EC2 Auto Scaling instance lifecycle",
         "docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-lifecycle.html"),
        ("13", "AWS Well-Architected — PERF04-BP04 Use load balancing to distribute traffic",
         "docs.aws.amazon.com/wellarchitected/latest/framework/perf_networking_load_balancing_distribute_traffic.html"),
        ("14", "AWS Well-Architected — REL10-BP01 Deploy the workload to multiple locations",
         "docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html"),
        ("15", "AWS Builder Center — How a Load Balancer Actually Works",
         "builder.aws.com — listeners, target groups y health checks"),
        ("16", "AWS News Blog — New Target Tracking Policies for EC2 Auto Scaling",
         "aws.amazon.com/blogs/aws/new-target-tracking-policies-for-ec2-auto-scaling"),
        ("17", "AWS Architecture Blog — Converting a stateful application to stateless",
         "aws.amazon.com/blogs/architecture/converting-stateful-application-to-stateless-using-aws-services"),
        ("18", "AWS ELB Best Practices — Workload Architecture (AZ)",
         "aws.github.io/aws-elb-best-practices/reliability/workload_architecture"),
        ("19", "Dean, J. y Barroso, L. A. (2013) — The Tail at Scale. CACM 56(2)",
         "cacm.acm.org/magazines/2013/2/160173-the-tail-at-scale — latencia de cola"),
        ("20", "AWS — Elastic Load Balancing pricing (LCU, NLCU, GLCU, Free Tier)",
         "aws.amazon.com/elasticloadbalancing/pricing"),
        ("21", "AWS Well-Architected — Definitions (scalability, elasticity)",
         "docs.aws.amazon.com/wellarchitected/latest/framework/definitions.html"),
        ("22", "AWS Architecture Blog — Architecting for Reliable Scalability",
         "aws.amazon.com/blogs/architecture/architecting-for-reliable-scalability"),
        ("23", "AWS Networking Best Practices — Load Balancing",
         "aws.github.io/aws-networking-best-practices/application-networking/load-balancing"),
        ("24", "AWS Builder Center — Understanding Scalability vs Elasticity",
         "builder.aws.com — vertical vs. horizontal"),
        ("25", "AWS Whitepaper — Web Application Hosting in the AWS Cloud",
         "docs.aws.amazon.com/pdfs/whitepapers/latest/web-application-hosting-best-practices"),
        ("26", "AWS Docs — Create a target tracking scaling policy",
         "docs.aws.amazon.com/autoscaling/ec2/userguide/policy_creating.html"),
        ("27", "AWS API Reference — CreateTargetGroup (defaults de health check)",
         "docs.aws.amazon.com/elasticloadbalancing/latest/APIReference/API_CreateTargetGroup.html"),
        ("28", "AWS Well-Architected — REL11-BP03 Automate healing on all layers",
         "docs.aws.amazon.com/wellarchitected/latest/framework/rel_withstand_component_failures_auto_healing_system.html"),
        ("29", "AWS Docs — ALB listener rules",
         "docs.aws.amazon.com/elasticloadbalancing/latest/application/listener-rules.html"),
        ("30", "AWS Docs — Register targets with your target group",
         "docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-register-targets.html"),
        ("31", "AWS Docs — CloudWatch metrics for Application Load Balancers",
         "docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-cloudwatch-metrics.html"),
        ("32", "AWS Docs — Scaling cooldowns for Amazon EC2 Auto Scaling",
         "docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-scaling-cooldowns.html"),
        ("33-36", "Terraform Registry — aws_lb, aws_lb_target_group, aws_autoscaling_group, aws_autoscaling_policy",
         "registry.terraform.io/providers/hashicorp/aws/latest/docs/resources"),
        ("37-38", "AWS CLI Reference — elbv2 y autoscaling",
         "docs.aws.amazon.com/cli/latest/reference/elbv2 · /autoscaling"),
    ]
    colw = (CW - 0.5) / 2
    per = 19
    for c in range(2):
        chunk = refs[c * per:(c + 1) * per]
        yy = y
        for n, t, u in chunk:
            d.text(s, ML + c * (colw + 0.5), yy, 0.62, 0.25, f"[{n}]",
                   size=8.5, color=ACCENT, bold=True, space_after=0)
            d.text(s, ML + c * (colw + 0.5) + 0.62, yy, colw - 0.62, 0.24, t,
                   size=8.5, color=INK, bold=True, space_after=0)
            d.text(s, ML + c * (colw + 0.5) + 0.62, yy + 0.2, colw - 0.62,
                   0.24, u, size=7.5, color=MUTED, space_after=0)
            yy += 0.46
    d.notes(s, "Todas las fuentes son documentos públicos y verificables. Para "
               "el trabajo final se exige citar al menos tres fuentes "
               "oficiales de AWS y una académica o de la industria. La "
               "referencia 19 (The Tail at Scale) sirve para explicar por qué "
               "la latencia de cola, y no solo el promedio, domina la "
               "experiencia del usuario a escala.")
