"""slides_part2.py — Health checks, diagnóstico y troubleshooting del ALB (13–20)."""

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from deck_lib import (INK, BODY, MUTED, ACCENT, ACCENT_D, BLUE, BLUE_D, TEAL,
                      TEAL_D, VIOLET, RED, GOLD, WHITE, PANEL, PANEL2, LINE,
                      CODE_BG, CODE_TX, FONT, MONO, SW, SH, ML, MR, CW)


def build(d):
    # ------------------------------------------------------------------ 13
    s, y = d.content_slide("Health checks: el corazón de la resiliencia",
                           kicker="ELB — health checks",
                           subtitle="El ALB no adivina si un nodo está sano: lo comprueba periódicamente con una petición real y retira el que falla.")
    # diagrama health check
    d.rect(s, ML, y, 6.15, 2.55, fill=PANEL)
    d.text(s, ML + 0.25, y + 0.16, 5.7, 0.3, "Ciclo de un health check",
           size=13, color=INK, bold=True, space_after=0)
    steps = [
        ("1", "Sondeo", "El ALB envía HTTP GET /healthz a cada target cada "
         "N segundos (15 s en el ejemplo) [4]"),
        ("2", "Resultado", "Si el código coincide con el matcher (200) y hay "
         "respuesta a tiempo → healthy"),
        ("3", "Umbrales", "Con 2 fallos consecutivos → unhealthy; con 2 "
         "éxitos → vuelve a healthy [4][27]"),
        ("4", "Ruteo", "El target unhealthy sale de rotación: el ALB deja de "
         "enviarle peticiones [5]"),
    ]
    yy = y + 0.55
    for n, t, desc in steps:
        d.rect(s, ML + 0.3, yy, 0.34, 0.34, fill=BLUE, shape=MSO_SHAPE.OVAL)
        d.text(s, ML + 0.3, yy + 0.075, 0.34, 0.25, n, size=11.5, color=WHITE,
               bold=True, align=PP_ALIGN.CENTER, space_after=0)
        d.text(s, ML + 0.78, yy + 0.01, 1.0, 0.3, t, size=12, color=BLUE_D,
               bold=True, space_after=0)
        d.text(s, ML + 1.75, yy + 0.01, 4.15, 0.45, desc, size=11,
               color=BODY, line_spacing=1.12, space_after=0)
        yy += 0.5
    d.callout(s, ML, y + 2.72, 6.15, 1.6,
              "Fail-open: si TODOS los targets registrados están unhealthy, "
              "el ALB enruta el tráfico a todos de todos modos. AWS lo hace "
              "para no devolver un 503 total cuando el health check está mal "
              "configurado; el síntoma típico es «la app responde bien por "
              "SSH pero el ALB da 503» [3][4][15].",
              label="Comportamiento que sorprende", accent=RED,
              fill=RGBColor(0xFE, 0xF0, 0xF0))
    d.text(s, 6.95, y, 5.65, 0.35, "Configuración por target group",
           size=14, color=INK, bold=True, space_after=0)
    d.table(s, 6.95, y + 0.42, 5.65, [
        ["Parámetro", "Default", "Buena práctica"],
        ["HealthCheckProtocol", "HTTP", "HTTPS si el target no termina TLS"],
        ["HealthCheckPath", "/", "/healthz o /ping: ruta barata y específica"],
        ["HealthCheckIntervalSeconds", "30", "10–15 s en apps que fallan rápido"],
        ["HealthCheckTimeoutSeconds", "5", "≤ intervalo; menor si el health "
         "check es local"],
        ["UnhealthyThresholdCount", "2", "2 para detectar rápido la caída"],
        ["HealthyThresholdCount", "5", "2–3 para reincorporar sin flapping"],
        ["Matcher (HttpCode)", "200", "200–299 si el endpoint devuelve 204"],
    ], col_widths=[2.25, 0.95, 2.75], row_h=0.44, header_h=0.38, size=10.5,
        header_fill=INK, bold_col=0)
    d.callout(s, 6.95, y + 4.28, 5.65, 1.0,
              "El health check debe probar la capacidad real de servir: si la "
              "app necesita la base de datos para responder, el endpoint debe "
              "verificar esa dependencia. Un «200 OK» que no toca la base de "
              "datos es una mentira que el ALB cree [23].",
              label="Regla de oro", accent=GOLD)
    d.notes(s, "Health check = el guardián. Explicar el fail-open con un "
               "ejemplo oral: si el endpoint /healthz devuelve 404 (porque la "
               "app expone /health y no /healthz), todos los targets quedan "
               "unhealthy y el ALB manda tráfico a todos (fail open) "
               "generando 503 si la app no acepta más carga. Mencionar el "
               "concepto de «flapping»: si el threshold de healthy es muy "
               "alto, la instancia entra y sale de rotación continuamente.")

    # ------------------------------------------------------------------ 14
    s, y = d.content_slide("Estados de un target y sus reason codes",
                           kicker="ELB — diagnóstico",
                           subtitle="Cuando algo falla, la consola dice por qué. Estos son los códigos que hay que saber leer.")
    rows = [
        ["Estado", "Significado", "Qué hacer"],
        ["initial", "Se acaba de registrar; todavía no pasa los health checks "
         "iniciales", "Esperar 30–90 s; si persiste, revisar SG y endpoint"],
        ["healthy", "Responde correctamente y recibe tráfico", "—"],
        ["unhealthy", "Falla el health check repetidamente",
         "Leer el reason code y corregir la causa raíz"],
        ["draining", "Se está deregistrando: deja de recibir peticiones nuevas "
         "pero termina las que tiene abiertas",
         "Normal durante un scale-in; el delay de deregistro debe cubrir el "
         "tiempo de las peticiones"],
        ["unused", "Registrado pero el target group no está en uso por ninguna "
         "regla", "Adjuntar el TG a una regla del listener"],
        ["unavailable", "Health checks deshabilitados en el TG",
         "Habilitar los health checks en el target group"],
    ]
    d.table(s, ML, y, 7.9, rows, col_widths=[1.3, 3.3, 3.3], row_h=0.62,
            header_h=0.4, size=10.5, header_fill=INK, bold_col=0)
    d.text(s, 8.85, y, 3.75, 0.35, "Reason codes frecuentes", size=14,
           color=INK, bold=True, space_after=0)
    codes = [
        ("Target.Timeout", "No hubo respuesta a tiempo: SG bloqueando o app "
         "colgada", RED),
        ("Target.ResponseCodeMismatch", "Respondió, pero el código no está "
         "en el matcher", GOLD),
        ("Target.FailedHealthChecks", "Conexión rechazada: app no escucha en "
         "ese puerto", RED),
        ("Elb.RegistrationInProgress", "Normal: la instancia se acaba de "
         "registrar", MUTED),
        ("Target.DeregistrationInProgress", "Normal durante un despliegue o "
         "scale-in", MUTED),
        ("Target.NotInUse", "El target group no está asociado a ninguna regla",
         VIOLET),
    ]
    yy = y + 0.42
    for code, desc, col in codes:
        d.rect(s, 8.85, yy, 3.75, 0.66, fill=WHITE, line=LINE, lw=0.75)
        d.rect(s, 8.85, yy, 0.055, 0.66, fill=col)
        d.text(s, 9.0, yy + 0.07, 3.5, 0.25, code, size=10.5, color=INK,
               bold=True, font="Courier New", space_after=0)
        d.text(s, 9.0, yy + 0.33, 3.5, 0.3, desc, size=9.5, color=MUTED,
               line_spacing=1.05, space_after=0)
        yy += 0.72
    d.notes(s, "Ejercicio rápido: proyectar la consola con un target en "
               "unhealthy y el reason code Target.Timeout, y pedir que "
               "identifiquen la causa (security group que no permite el "
               "tráfico del ALB al puerto del health check). Es el error "
               "número uno en laboratorios.")

    # ------------------------------------------------------------------ 15
    s, y = d.content_slide("Las tres rutas del tráfico en el ALB",
                           kicker="ELB — resiliencia",
                           subtitle="Cómo decide el balanceador a qué Availability Zone enrutar cuando una de ellas se degrada.")
    d.text(s, ML, y, 6.0, 0.35, "Distribución entre zonas (cross-zone)",
           size=14, color=INK, bold=True, space_after=0)
    d.bullets(s, ML, y + 0.42, 6.0, 2.6, [
        ("Activado (default en ALB): cada nodo del balanceador puede enviar "
         "tráfico a los targets de todas las AZ habilitadas → mejor "
         "distribución y resiliencia de zona [5][13]", 0),
        ("Desactivado por target group: cada nodo enruta solo a su propia AZ "
         "→ aislamiento de zona (AZI) y menor latencia, a costa de una "
         "distribución desigual [5][18]", 0),
        ("Requisito operativo: todas las AZ habilitadas del ALB deben tener "
         "targets registrados; una AZ sin targets es un punto único de "
         "falla [18]", 0),
    ], size=12, bullet_color=BLUE, space_after=7)
    d.text(s, ML, y + 3.25, 6.0, 0.35, "Umbrales de salud por zona",
           size=14, color=INK, bold=True, space_after=0)
    d.bullets(s, ML, y + 3.67, 6.0, 1.6, [
        ("target_group_health.dns_failover: si los targets sanos de la AZ "
         "bajan del mínimo, el balanceador se marca como unhealthy en DNS y "
         "Route 53 envía el tráfico a otras AZ [3]", 0),
        ("target_group_health.unhealthy_state_routing: en vez de sacar la AZ, "
         "se envía tráfico a todos los targets disponibles (incluidos los no "
         "sanos) para no sobrecargar a los pocos sanos [3]", 0),
    ], size=12, bullet_color=TEAL, space_after=7)
    d.rect(s, 6.95, y, 5.65, 3.0, fill=PANEL)
    d.text(s, 7.2, y + 0.18, 5.15, 0.3, "Escenario: una AZ se degrada",
           size=13, color=INK, bold=True, space_after=0)
    d.box(s, 7.2, y + 0.62, 1.35, 0.72, "AZ-a", "2 instances\nhealthy",
          fill=RGBColor(0xE6, 0xF7, 0xF5), line=TEAL, color=TEAL_D, size=12,
          sub_size=9)
    d.box(s, 8.75, y + 0.62, 1.35, 0.72, "AZ-b", "2 instances\nunhealthy",
          fill=RGBColor(0xFE, 0xEC, 0xEC), line=RED, color=RED, size=12,
          sub_size=9)
    d.box(s, 10.3, y + 0.62, 1.35, 0.72, "AZ-c", "2 instances\nhealthy",
          fill=RGBColor(0xE6, 0xF7, 0xF5), line=TEAL, color=TEAL_D, size=12,
          sub_size=9)
    d.text(s, 7.2, y + 1.5, 5.15, 0.85,
           "Con cross-zone ON: el nodo de AZ-b sigue repartiendo tráfico a los "
           "targets de AZ-a y AZ-c. Con cross-zone OFF y DNS failover: AZ-b se "
           "marca unhealthy en Route 53 y sale de la rotación de DNS.",
           size=10.5, color=BODY, line_spacing=1.15, space_after=0)
    d.callout(s, 6.95, y + 3.2, 5.65, 2.05,
              "Decisión práctica: active cross-zone balancing en target "
              "groups con pocas instancias. Active DNS failover cuando la "
              "continuidad entre zonas importa más que el balanceo fino "
              "—p. ej. una app con pocos nodos por zona. En la práctica, la "
              "mayoría de equipos usa cross-zone ON y deja el failover DNS "
              "para casos de carga crítica [3][18].",
              label="Cómo decidir", accent=GOLD)
    d.notes(s, "Mencionar Route 53 como pieza complementaria: el ALB no es "
               "el único responsable de enrutar entre zonas; DNS también "
               "participa. No profundizar en zonal shift (ARC) — solo "
               "mencionar que existe para casos de Recuperación de zona.")

    # ------------------------------------------------------------------ 16
    s, y = d.content_slide("Seguridad: la cadena de security groups",
                           kicker="ELB — seguridad",
                           subtitle="El error de configuración más común en laboratorios: 503 con la aplicación perfectamente sana.")
    # diagrama SG chain
    d.rect(s, ML, y, 7.4, 2.85, fill=PANEL)
    d.text(s, ML + 0.25, y + 0.16, 6.9, 0.3,
           "Reglas mínimas que deben existir (id → id, no CIDR → CIDR)",
           size=13, color=INK, bold=True, space_after=0)
    d.box(s, ML + 0.35, y + 0.62, 2.0, 0.85, "SG del ALB", "internet-facing",
          fill=WHITE, line=LINE, color=INK, size=12.5, sub_size=10)
    d.box(s, ML + 2.75, y + 0.62, 2.0, 0.85, "SG de las instancias",
          "ALB SG como origen", fill=WHITE, line=LINE, color=INK, size=12.5,
          sub_size=10)
    d.box(s, ML + 5.15, y + 0.62, 1.9, 0.85, "App", "puerto 8080",
          fill=RGBColor(0xE6, 0xF7, 0xF5), line=TEAL, color=TEAL_D, size=12.5,
          sub_size=10)
    d.arrow(s, ML + 2.4, y + 1.04, ML + 2.72, y + 1.04, color=BLUE, lw=2)
    d.arrow(s, ML + 4.8, y + 1.04, ML + 5.12, y + 1.04, color=BLUE, lw=2)
    rules = [
        ("SG ALB · inbound", "0.0.0.0/0 → :80 y :443 (o VPC CIDR si es "
         "internal)"),
        ("SG ALB · outbound", "→ SG de instancias, puertos de listener y de "
         "health check"),
        ("SG instancias · inbound", "origen = SG del ALB, puerto de la app y "
         "puerto de health check"),
    ]
    yy = y + 1.65
    for t, desc in rules:
        d.text(s, ML + 0.35, yy, 2.15, 0.35, t, size=10.5, color=BLUE_D,
               bold=True, space_after=0)
        d.text(s, ML + 2.6, yy, 4.45, 0.35, desc, size=10.5, color=BODY,
               space_after=0)
        yy += 0.38
    d.bullets(s, ML, y + 3.05, 7.4, 2.2, [
        ("Referenciar el SG del ALB por su id (sg-0abc…) y no por un CIDR: "
         "el balanceador cambia de IPs y el SG sigue siendo válido [23]", 0),
        ("Abrir el puerto del health check en el SG de las instancias: si no, "
         "el ALB no puede sondear y marca todo unhealthy [23]", 0),
        ("Un ALB «internal» solo acepta tráfico desde la VPC; uno "
         "«internet-facing» necesita 0.0.0.0/0 en el puerto del listener", 0),
    ], size=12, bullet_color=BLUE, space_after=7)
    d.card(s, 8.35, y, 4.25, 2.35, "TLS y certificados",
           ["El listener HTTPS termina TLS con un certificado de ACM; el "
            "tráfico hacia el target puede ir en HTTP plano [2].",
            "Offloading: la app no gasta CPU en criptografía y se puede "
            "gestionar la rotación de certificados en un solo lugar [13].",
            "Con AWS WAF delante del ALB se filtran IPs maliciosas y rate "
            "limiting antes de tocar la app."], accent=VIOLET, icon="🔒")
    d.card(s, 8.35, y + 2.5, 4.25, 2.75, "Checklist de troubleshooting",
           ["1. ¿El SG de las instancias permite el tráfico del SG del ALB en "
            "el puerto de la app?",
            "2. ¿El SG del ALB permite salida hacia ese puerto?",
            "3. ¿El puerto de health check coincide con el de la app?",
            "4. ¿El endpoint /healthz devuelve el código del matcher (200)?",
            "5. ¿La app escucha en 0.0.0.0 y no solo en 127.0.0.1?",
            "6. ¿El listener está en el puerto que el health check usa?"],
           accent=RED, icon="✓", body_size=11)
    d.notes(s, "Esta es la diapositiva que más tiempo se lleva al final de "
               "la clase. Hacer el ejercicio de diagnóstico en vivo si hay "
               "tiempo. Recordar: el tráfico del health check viaja por el "
               "mismo camino que el tráfico real; si uno funciona el otro "
               "también.")

    # ------------------------------------------------------------------ 17
    s, y = d.content_slide("Auto Scaling: qué es y por qué existe",
                           kicker="Auto Scaling — fundamentos",
                           subtitle="Un grupo de instancias que mantiene el tamaño correcto, se repara solo y crece o encoge según la demanda.")
    d.bullets(s, ML, y, 6.85, 3.5, [
        ("Un Auto Scaling group (ASG) es una colección de instancias EC2 con "
         "una capacidad mínima, una deseada y una máxima [7]", 0),
        ("Garantiza que el grupo nunca baja del mínimo: si una instancia "
         "muere, lanza otra [7][28]", 0),
        ("Si define una capacidad deseada, la mantiene: el grupo siempre "
         "tiene ese número de instancias [7]", 0),
        ("Nunca supera el máximo: es el freno de presupuesto y de protection "
         "de la cuenta [7]", 0),
        ("Las políticas de escalado ajustan la capacidad deseada según "
         "métricas, calendarios o cifras predefinidas [10]", 0),
        ("Se integra con ELB: registra y deregistra instancias del balanceador "
         "de forma automática, sin tocar la app [11]", 0),
        ("Cobra por lo que ejecuta: el ASG no tiene tarifa propia; se paga la "
         "instancia y los servicios asociados [20]", 0),
    ], size=13, bullet_color=TEAL, space_after=8)
    d.rect(s, 7.85, y, 4.75, 3.55, fill=PANEL)
    d.text(s, 8.1, y + 0.18, 4.25, 0.3, "Las tres capacidades", size=13,
           color=INK, bold=True, space_after=0)
    d.box(s, 8.1, y + 0.6, 1.25, 0.95, "Mínima", "1\npiso de servicio",
          fill=RGBColor(0xE6, 0xF7, 0xF5), line=TEAL, color=TEAL_D, size=12,
          sub_size=9)
    d.box(s, 9.5, y + 0.6, 1.25, 0.95, "Deseada", "2\nobjetivo actual",
          fill=RGBColor(0xEF, 0xF4, 0xFE), line=BLUE, color=BLUE_D, size=12,
          sub_size=9)
    d.box(s, 10.9, y + 0.6, 1.25, 0.95, "Máxima", "8\ntecho de seguridad",
          fill=RGBColor(0xFD, 0xF2, 0xE3), line=GOLD, color=ACCENT_D, size=12,
          sub_size=9)
    d.text(s, 8.1, y + 1.72, 4.25, 1.6,
           "Si la capacidad desired cae por debajo de la mínima (p. ej. un "
           "scale-in Manual), Auto Scaling la vuelve a subir. Si una "
           "política pide más que el máximo, el grupo se queda en el "
           "máximo: nunca se viola el techo [7][10].",
           size=11, color=BODY, line_spacing=1.18, space_after=0)
    d.callout(s, 7.85, y + 3.7, 4.75, 1.4,
              "El mínimo no es opcional: es lo que garantiza que el servicio "
              "siga respondiendo cuando la demanda cae a cero (por ejemplo, "
              "de madrugada). Poner min=0 solo es sensato con un ALB que "
              "tolera cero targets [3][7].",
              label="Diseño del mínimo", accent=ACCENT)
    d.notes(s, "Analogía: el ASG es el thermostat de la capacidad y el ALB es "
               "el que reparte. Un termostato sin sistema de distribución "
               "no calienta la casa: por eso los dos van juntos. Preguntar "
               "qué pasa si min=0 y la app no tiene estado: el servicio "
               "desaparece por completo en horas valle.")

    # ------------------------------------------------------------------ 18
    s, y = d.content_slide("Anatomía de un Auto Scaling group",
                           kicker="Auto Scaling — componentes",
                           subtitle="Siete piezas que hay que configurar; el Launch Template es la que más se olvida.")
    comps = [
        ("Launch Template", "Plantilla de la instancia: AMI, tipo, SG, IAM, "
         "user data, tags, key pair. Reemplazó a las launch configurations [8]",
         TEAL),
        ("Desired capacity", "Número de instancias que el grupo quiere "
         "mantener ahora mismo. Es el valor que cambia al escalar [7]", BLUE),
        ("Min / Max size", "Límites duros del grupo. Definen el rango en el "
         "que puede moverse la capacidad [7]", GOLD),
        ("Subnets y AZs", "Dónde se lanzan las instancias. Usar subnets en "
         "dos o más AZ es la base de la alta disponibilidad [8][14]", VIOLET),
        ("Políticas de escalado", "Target tracking, step scaling, scaling "
         "programado y predictivo: el «cuándo» y el «cuánto» [10]", ACCENT),
        ("Health checks", "El ASG puede usar los health checks del ELB "
         "para reemplazar instancias que fallan [11][28]", RED),
        ("Lifecycle hooks y protección", "Pausar el lanzamiento o la "
         "terminación para ejecutar acciones; proteger instancias críticas "
         "del scale-in [12]", MUTED),
    ]
    cw = (CW - 3 * 0.25) / 4
    for i, (t, desc, col) in enumerate(comps):
        x = ML + (i % 4) * (cw + 0.25)
        yy = y + (i // 4) * 1.65
        d.card(s, x, yy, cw, 1.5, t, desc, accent=col, title_size=13.5,
               body_size=11)
    d.code_block(s, ML, y + 3.4, 7.6, 2.2, [
        ("# Launch template: define CÓMO se crea una instancia", RGBColor(0x9C, 0xB6, 0xD4)),
        ("aws ec2 create-launch-template --name lt-web \\", CODE_TX),
        ("  --launch-template-data file://lt-web.json", CODE_TX),
        ("", CODE_TX),
        ("# Auto Scaling group: define DÓNDE, CUÁNTO y CÓMO escala", RGBColor(0x9C, 0xB6, 0xD4)),
        ("aws autoscaling create-auto-scaling-group \\", CODE_TX),
        ("  --auto-scaling-group-name asg-web \\", CODE_TX),
        ("  --launch-template LaunchTemplateId=$LT_ID \\", CODE_TX),
        ("  --min-size 2 --max-size 8 --desired-capacity 2 \\", CODE_TX),
        ("  --vpc-zone-identifier $SUBNET_A,$SUBNET_B \\", CODE_TX),
        ("  --target-group-arns $TG_ARN \\", CODE_TX),
        ("  --health-check-type ELB --health-check-grace-period 300", CODE_TX),
    ], title="AWS CLI — el grupo y su plantilla", size=10)
    d.card(s, 8.6, y + 3.4, 4.0, 2.2, "Launch Template vs. Launch Configuration",
           ["La Launch Configuration está en desuso: no permite versiones, "
            "ni metering tags, ni user data override [8].",
            "El Launch Template sí: se versiona ($Latest, $Default, "
            "número de versión), lo que permite hacer rollback.",
            "Regla: siempre Launch Template en coursework y en producción."],
           accent=ACCENT, icon="LT", body_size=11)
    d.notes(s, "Subrayar el flag --target-group-arns: es el que conecta el ASG "
               "con el ALB y hace que las instancias nuevas se registren "
               "solas. Y --health-check-grace-period: sin él, una instancia "
               "puede ser considerada unhealthy y reemplazada antes de que "
               "termine de arrancar (el error clásico del «bucle de "
               "reemplazo»).")

    # ------------------------------------------------------------------ 19
    s, y = d.content_slide("Ciclo de vida de una instancia dentro del grupo",
                           kicker="Auto Scaling — ciclo de vida",
                           subtitle="Qué le pasa a una instancia desde que se lanza hasta que desaparece (y qué hace el ALB mientras tanto).")
    # timeline
    d.rect(s, ML, y, CW, 2.6, fill=PANEL)
    states = [
        ("Pending", "Se lanza con el Launch Template. Se le cobra desde este "
         "momento [12]", MUTED),
        ("Pending:Wait", "Si hay lifecycle hook de lanzamiento, espera una "
         "acción externa (registrar en el inventario, configurar) [12]", GOLD),
        ("InService", "Configurada y sana: se registra en el ALB y empieza a "
         "recibir tráfico [12]", TEAL),
        ("Standby", "Fuera de servicio pero administrada por el grupo: útil "
         "para mantenimiento [12]", VIOLET),
        ("Terminating:Wait", "Lifecycle hook de terminación: permite drenar "
         "y notificar antes de morir [12]", GOLD),
        ("Terminating → Terminated", "Se deregistra del ALB y se apaga. "
         "Cobra hasta el final [12]", RED),
    ]
    bw = (CW - 0.7 - 5 * 0.18) / 6
    for i, (t, desc, col) in enumerate(states):
        x = ML + 0.35 + i * (bw + 0.18)
        d.box(s, x, y + 0.55, bw, 0.62, t, fill=WHITE, line=col, color=col,
              size=11, sub_size=9)
        d.text(s, x, y + 1.28, bw, 0.9, desc, size=9.5, color=BODY,
               line_spacing=1.12, space_after=0)
        if i < 5:
            d.arrow(s, x + bw + 0.02, y + 0.86, x + bw + 0.16, y + 0.86,
                    color=MUTED, lw=1.25)
    d.callout(s, ML, y + 0.18, 3.0, 0.32, "", label=None, accent=None,
              fill=PANEL)
    d.text(s, ML + 0.35, y + 2.22, 11.0, 0.3,
           "Reglas de oro del ciclo de vida: la instancia se factura desde "
           "el lanzamiento; el ALB la registra antes de marcarla InService; "
           "al terminar, se deregistra y drena las conexiones abiertas.",
           size=10.5, color=MUTED, italic=True, space_after=0)
    d.bullets(s, ML, y + 2.85, 6.1, 2.4, [
        ("Scale-out: el ASG lanza instancias usando el Launch Template y las "
         "registra en el ALB automáticamente [11][12]", 0),
        ("Scale-in: elige qué instancia terminar según la termination policy "
         "(default, oldest instance, oldest launch configuration…) [12]", 0),
        ("Deregistration delay (por defecto 300 s en ALB): tiempo que el "
         "target sigue en rotación mientras termina las peticiones en "
         "vuelo; cortarlo antes produce 502 y peticiones cortadas [23]", 0),
        ("Lifecycle hooks: permiten ejecutar scripts (registro, "
         "notificación, backup) sin bloquear el grupo [12]", 0),
    ], size=12, bullet_color=TEAL, space_after=7)
    d.bullets(s, 7.35, y + 2.85, 5.25, 2.4, [
        ("Health check type ELB: el ASG considera unhealthy a la instancia "
         "que el balanceador marca como unhealthy y la reemplaza [11]", 0),
        ("Health check grace period: tiempo que Auto Scaling espera antes de "
         "aplicar el health check; sin él, las instancias sanas recién "
         "lanzadas pueden entrar en un ciclo de reemplazo [11]", 0),
        ("Instance refresh y rolling updates: reemplazo progresivo para no "
         "dejar el servicio sin capacidad [12]", 0),
        ("Scale-in protection: marca instancias que no deben terminarse "
         "durante un scale-in [12]", 0),
    ], size=12, bullet_color=BLUE, space_after=7)
    d.notes(s, "Insistir en el concepto de «drenaje» (draining). Si el ALB "
               "termina una instancia de golpe, las peticiones en vuelo "
               "reciben 502. Por eso existe el deregistration delay y por eso "
               "el ciclo de vida tiene el estado draining. Preguntar cuánto "
               "debe ser ese delay en una API con streaming de video.")

    # ------------------------------------------------------------------ 20
    s = d.section_slide("02", "Auto Scaling",
                        "El motor que decide cuántas instancias debe haber, "
                        "cuándo añadirlas y cuándo retirarlas.",
                        ["Políticas de escalado: static, scheduled, step, "
                         "target tracking y predictivo",
                         "Target tracking en detalle: el «termostato» y las "
                         "métricas válidas",
                         "Ciclo de vida, deregistration delay y hooks",
                         "Errores típicos de escalado y cómo evitarlos"])
    d.notes(s, "Transición al bloque 2. Enfatizar que Auto Scaling sin una "
               "política de escalado es solo un «reemplazador de instancias "
               "rotas»: útil, pero no elástico.")
