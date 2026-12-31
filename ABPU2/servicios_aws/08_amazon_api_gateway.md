# Amazon API Gateway - Ficha técnica especializada

## 1. Qué es el servicio

Amazon API Gateway es un servicio totalmente gestionado para crear, publicar, mantener, monitorear y proteger APIs a cualquier escala. Soporta tres tipos de API: REST APIs, HTTP APIs y WebSocket APIs. Actúa como puerta de entrada para aplicaciones backend, puede autenticar solicitudes, limitar tasas (rate limiting), transformar solicitudes y respuestas, y cachear respuestas.

En el proyecto AllpaOrigen, API Gateway es candidato para exponer los microservicios FastAPI del backend (auth-service, exped-service, diagnostico-service, supplier-service, sender-service) hacia el FrontEnd y la App_Mobile, ya sea en la arquitectura serverless (detrás de AWS Lambda) o como capa de entrada frente a contenedores ECS Fargate o instancias EC2.

## 2. Mejor forma de aprovecharlo en el proyecto

- Usar HTTP APIs para exponer los microservicios FastAPI: son más baratos (aproximadamente un tercio del costo de REST APIs) y tienen menor latencia, ideales para proxy a Lambda o backends HTTP con autenticación JWT.
- Usar REST APIs solo si se requieren características avanzadas: usage plans, API keys, validación de solicitudes, caché, integración con AWS WAF o endpoints privados.
- Configurar throttling y quotas por etapa para proteger los servicios backend de picos de tráfico.
- Habilitar autenticación con Amazon Cognito o JWT si se quiere validar tokens en la capa de entrada sin modificar cada microservicio.
- Usar caché opcional solo si los endpoints son de lectura frecuente y los datos no cambian seguido; el caché se cobra por hora.
- Nunca exponer endpoints internos de servidor a servidor (S2S) al navegador; el BFF del FrontEnd debe ser el único punto de entrada para el cliente.
- Para comunicación interna entre servicios dentro de una VPC, considerar Private APIs mediante AWS PrivateLink, que elimina cargos de transferencia de datos salida pero añade cargos de VPC endpoint.
- Monitorear con CloudWatch y AWS WAF si se requiere protección contra ataques web.

## 3. Costos y modos de pago (us-east-1, referencia)

API Gateway se paga por solicitudes recibidas y transferencia de datos salida. No hay cuota mínima ni compromiso inicial.

### REST API

| Volumen mensual | Precio por millón de solicitudes |
|---|---|
| Primeros 333 millones | $3.50 |
| Siguientes 667 millones (333M a 1B) | $2.80 |
| Siguientes 19 mil millones (1B a 20B) | $2.38 |
| Más de 20 mil millones | $1.51 |

### HTTP API

| Volumen mensual | Precio por millón de solicitudes |
|---|---|
| Primeros 300 millones | $1.00 |
| Más de 300 millones | $0.90 |

### WebSocket API

| Concepto | Precio |
|---|---|
| Mensajes (primeros 1 mil millones) | $1.00 por millón |
| Minutos de conexión | $0.25 por millón de minutos |

### Caché (solo REST API)

| Tamaño de caché | Precio por hora | Precio por mes (730 horas) |
|---|---|---|
| 0.5 GB | $0.020 | $14.60 |
| 1.6 GB | $0.038 | $27.74 |
| 6.1 GB | $0.200 | $146.00 |
| 13.5 GB | $0.250 | $182.50 |
| 28.4 GB | $0.500 | $365.00 |
| 58.2 GB | $1.000 | $730.00 |
| 118 GB | $1.900 | $1,387.00 |
| 237 GB | $3.800 | $2,774.00 |

### Private APIs (AWS PrivateLink)

| Concepto | Precio |
|---|---|
| VPC endpoint por AZ por hora | $0.01 |
| Procesamiento de datos por GB | $0.01 |

Datos adicionales:
- Transferencia de datos salida: se factura a las tarifas de transferencia de datos de EC2 (aprox. $0.09 por GB a internet después de los primeros 100 GB gratis agregados entre servicios). No hay cargo por transferencia de datos salida para Private APIs, pero aplican cargos de AWS PrivateLink.
- Caché para REST API: se cobra por hora independientemente del tráfico o hit rate.

Ejemplo: 10 millones de solicitudes al mes. REST API: $35.00. HTTP API: $10.00.

## 4. Planes de pago

- **Pago por uso (Pay-as-you-go):** se paga por millón de solicitudes y transferencia de datos salida, sin compromisos.
- **Nivel gratuito (Free Tier):** 12 meses para cuentas nuevas, incluye 1 millón de solicitudes REST, 1 millón de solicitudes HTTP, 1 millón de mensajes WebSocket y 750,000 minutos de conexión al mes.

## 5. Requisitos

- Definición de la API (REST o HTTP) con recursos, métodos y tipos de integración.
- Integración de backend: AWS Lambda, HTTP (para apuntar a contenedores o instancias), o AWS Service Proxy.
- Esquema de autorización: IAM, Cognito User Pools, JWT, Lambda authorizer o API keys.
- Stage (etapa) de implementación (dev, test, prod, etc.).
- Dominio personalizado opcional con certificado de AWS Certificate Manager (ACM).
- Security groups si el backend está en una VPC privada.

## 6. Consideraciones para AllpaOrigen

Ventaja: centraliza el punto de entrada de todas las APIs del núcleo, permite rate limiting y autenticación sin modificar los microservicios, y se escala automáticamente. Desventaja: añade una capa de costo por solicitud; para tráfico muy alto, el costo de API Gateway se suma al del backend. Para el proyecto, HTTP API es la opción recomendada por su menor costo, salvo que se necesiten las funcionalidades avanzadas de REST API.

## 7. Referencia

Página oficial: https://aws.amazon.com/api-gateway/pricing/
Documentación: https://docs.aws.amazon.com/apigateway/latest/developerguide/