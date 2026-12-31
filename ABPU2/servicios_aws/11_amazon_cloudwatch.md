# Amazon CloudWatch - Ficha técnica especializada

## 1. Qué es el servicio

Amazon CloudWatch es un servicio de monitoreo y observabilidad para recursos de AWS y aplicaciones ejecutadas en AWS o en instalaciones locales. Recopila y rastrea métricas, recopila y monitoriza archivos de registro, establece alarmas y reacciona automáticamente a cambios en los recursos. Ofrece dashboards, consultas Logs Insights y alarmas para notificar o activar acciones de escalado.

En el proyecto AllpaOrigen, CloudWatch es el punto central para la observabilidad del núcleo EUDR: logs de los microservicios FastAPI, métricas de CPU y memoria de ECS Fargate o EC2, alarmas de bases de datos RDS, y dashboards unificados para el estado de auth-service, exped-service, diagnostico-service, supplier-service y el FrontEnd.

## 2. Mejor forma de aprovecharlo en el proyecto

- Enviar logs de todos los contenedores y funciones a CloudWatch Logs usando el controlador de logs de AWS (awslogs) o la extensión de Lambda.
- Crear métricas personalizadas para eventos de negocio (por ejemplo, registros de productores, expedientes creados, anclajes blockchain) si se requiere monitoreo funcional.
- Configurar alarmas estándar para CPU, memoria, errores 5xx y latencia de los servicios críticos, con notificación vía Amazon SNS.
- Crear dashboards personalizados por servicio o por entorno (dev, preprod, prod) para visualizar el estado en tiempo real.
- Usar Logs Insights para consultar errores y trazas de los microservicios sin mover los logs a otra herramienta.
- Para aplicaciones con muchas métricas personalizadas, evaluar el uso de métricas de OpenTelemetry o Prometheus según el presupuesto, ya que CloudWatch puede encarecerse con miles de métricas.
- Mantener el número de alarmas y dashboards bajo control, ya que cada uno tiene costo mensual.
- Usar Contributor Insights para analizar datos de alta cardinalidad en los logs (por ejemplo, qué usuarios o IPs generan más errores).
- Usar Application Signals para obtener métricas doradas y visibilidad de transacciones de las aplicaciones.

## 3. Costos y modos de pago (us-east-1, referencia)

CloudWatch no tiene cuota mensual mínima ni plan de suscripción. Cada funcionalidad se cobra por separado. El nivel gratuito incluye:

- Métricas básicas enviadas por servicios de AWS (EC2, S3, etc.): sin cargo.
- 10 métricas personalizadas o de monitoreo detallado.
- 1 millón de solicitudes de API (excepto GetMetricData, GetInsightRuleReport y GetMetricWidgetImage, que siempre se cobran).
- 5 GB de datos de log (ingestión, almacenamiento y escaneo de Logs Insights).
- 3 dashboards personalizados con hasta 50 métricas cada uno.
- 10 alarmas de métrica de resolución estándar.
- 1,800 minutos de Live Tail al mes.
- 1 regla de Contributor Insights y el primer millón de eventos que coincidan con la regla.

| Concepto | Precio (us-east-1) |
|---|---|
| Métricas personalizadas y detalladas (primeras 10,000) | $0.30 por métrica al mes |
| Métricas personalizadas (siguientes 240,000) | $0.10 por métrica al mes |
| Métricas personalizadas (siguientes 750,000) | $0.05 por métrica al mes |
| Métricas personalizadas (más de 1,000,000) | $0.02 por métrica al mes |
| Solicitudes de API (por ejemplo, PutMetricData) | $0.01 por cada 1,000 solicitudes |
| GetMetricData | $0.01 por cada 1,000 métricas solicitadas (siempre se cobra) |
| Ingestión de logs, clase Standard | $0.50 por GB |
| Ingestión de logs, clase Infrequent Access | $0.25 por GB |
| Almacenamiento de logs | $0.03 por GB-mes |
| Consultas Logs Insights | $0.005 por GB escaneado |
| Alarma estándar (por métrica de alarma) | $0.10 por métrica al mes |
| Alarma de alta resolución (periodo menor a 60 segundos) | $0.30 por métrica al mes |
| Alarma compuesta | $0.50 por alarma al mes |
| Alarma de detección de anomalías | $0.30 por alarma estándar, $0.90 alta resolución |
| Dashboard personalizado (más de los 3 gratuitos) | $3.00 por dashboard al mes |
| Contributor Insights (regla) | $0.50 por regla al mes |
| Contributor Insights (eventos coincidentes) | $0.02 por millón de eventos |
| Application Signals (tras 3 meses gratis) | $1.50 por millón de señales (primeros 100M), luego $0.75 |

Ejemplo aproximado para una operación mediana: 500 GB de logs ingeridos, 2,000 métricas personalizadas, 200 alarmas estándares, 10 dashboards y consultas de Insights pueden superar los $1,000 mensuales si no se controla el volumen.

## 4. Planes de pago

- **Pago por uso (Pay-as-you-go):** se paga por cada metro utilizado (ingestión de logs, métricas, alarmas, dashboards, consultas).
- **Nivel gratuito:** las cantidades mencionadas arriba son gratuitas cada mes, sin fecha de finalización para la mayoría, aunque algunas solo aplican 12 meses para cuentas nuevas.

## 5. Requisitos

- Roles de IAM con permisos cloudwatch:PutMetricData, logs:CreateLogGroup, logs:PutLogEvents, etc.
- Agente de CloudWatch o controlador de logs instalado en instancias EC2 si se envían logs desde allí.
- Para ECS Fargate: configurar logDriver en la definición de tarea.
- Para alarmas: definir el tema de Amazon SNS para notificaciones.
- Para dashboards: crear y guardar la configuración del dashboard en CloudWatch.

## 6. Consideraciones para AllpaOrigen

Ventaja: observabilidad centralizada sin instalar servidores de monitoreo; esencial para detectar fallos en auth-service, exped-service o el anchor-worker. Desventaja: el costo puede crecer rápidamente si se ingieren muchos GB de logs (diagnostico-service genera logs de análisis y vuelos) o se crean miles de métricas personalizadas. Para el proyecto, se recomienda empezar con el nivel gratuito, usar logs en clase Standard solo para lo esencial, y limitar alarmas a los servicios críticos.

## 7. Referencia

Página oficial: https://aws.amazon.com/cloudwatch/pricing/
Documentación: https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/