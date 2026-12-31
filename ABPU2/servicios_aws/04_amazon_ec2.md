# Amazon EC2 - Ficha técnica especializada

## 1. Qué es el servicio

Amazon Elastic Compute Cloud (EC2) es un servicio de computación en la nube que ofrece instancias virtuales (servidores) con capacidad de cómputo configurable. El usuario elige el sistema operativo, el tipo de instancia, el almacenamiento y la red, y tiene control total del entorno. Se paga por hora o por segundo de uso, según el modelo de compra seleccionado.

En el proyecto AllpaOrigen, EC2 es candidato para ejecutar los microservicios FastAPI con Docker o Docker Compose, de forma similar al entorno local actual. También puede usarse para ejecutar un nodo propio de Polygon para el anchor-worker, o como infraestructura subyacente si se prefiere no usar contenedores gestionados ni serverless.

## 2. Mejor forma de aprovecharlo en el proyecto

- Usar instancias Linux con Docker para replicar el Compose local en la nube (auth-service, exped-service, diagnostico-service, supplier-service, sender-service).
- Colocar un Application Load Balancer (ALB) delante de las instancias para distribuir tráfico y terminar TLS.
- Usar Auto Scaling Groups para ajustar el número de instancias según la demanda.
- Usar Amazon EBS para almacenamiento persistente de los volúmenes de las instancias y Amazon S3 para objetos grandes.
- Para cargas predecibles y constantes, usar Savings Plans o Reserved Instances para reducir el costo hasta un 72 % frente a On-Demand.
- Para cargas tolerantes a interrupciones (procesamiento por lotes, pruebas, workers no críticos), usar Spot Instances con descuentos de hasta el 90 %.
- Para requisitos de cumplimiento o licencias BYOL, considerar Dedicated Hosts o Dedicated Instances.
- Para garantizar capacidad en una zona específica, usar Capacity Reservations.
- Nunca usar EC2 para el frontend si se quiere despliegue continuo sencillo; Amplify o Fargate son más adecuados.

## 3. Costos y modos de pago (us-east-1, referencia)

EC2 ofrece varios modelos de compra. Los precios varían por tipo de instancia, región, sistema operativo y tenencia.

| Modelo de compra | Descripción | Descuento estimado vs On-Demand | Compromiso |
|---|---|---|---|
| On-Demand Instances | Pago por hora o segundo, sin compromiso | Precio base (sin descuento) | Ninguno |
| Savings Plans (Compute) | Compromiso de gasto por hora, 1 o 3 años | Hasta 66 % | 1 o 3 años |
| Savings Plans (EC2 Instance) | Compromiso a familia de instancia en región, 1 o 3 años | Hasta 72 % | 1 o 3 años |
| Reserved Instances | Compromiso a configuración específica, 1 o 3 años | Hasta 72 % (heredado, menos recomendado) | 1 o 3 años |
| Spot Instances | Capacidad no utilizada, interrumpible | Hasta 90 % | Ninguno (puede ser reclamado) |
| Dedicated Hosts | Servidor físico dedicado | Variable | On-Demand o Reserva de host |
| Dedicated Instances | Hardware de un solo inquilino | Variable | Según uso |
| Capacity Reservations | Capacidad garantizada en una AZ | Tarifa On-Demand (sin descuento propio) | Ninguno (o mínimo 14 días para futuro-dated) |

### Dedicated Hosts
- Se paga por host físico, no por instancia.
- Reservas de host pueden proporcionar hasta un 70 % de descuento vs On-Demand.
- Opciones de pago: All Upfront, Partial Upfront, No Upfront.

### Capacity Reservations
- Se factura a la tarifa On-Demand ya se use o no la capacidad.
- Las reservas futuras (future-dated) tienen un compromiso mínimo de 14 días.
- Pueden combinarse con Savings Plans o Reserved Instances regionales para reducir costos.

La facturación es por segundo con un mínimo de 60 segundos. El almacenamiento EBS se cobra por GB-mes y por IOPS si se aprovisionan.

Ejemplo referencial (us-east-1, Linux): una instancia de propósito general (tipo m7g.large, 2 vCPU, 8 GB) puede costar alrededor de $0.096 por hora On-Demand, aproximadamente $70 por mes si se mantiene encendida 24/7. Con Spot, el costo puede reducirse drásticamente, pero la instancia puede ser terminada con 2 minutos de aviso.

## 4. Planes de pago

- **On-Demand:** pago por uso, sin compromisos, máxima flexibilidad.
- **Savings Plans:** descuento por compromiso de gasto horario durante 1 o 3 años. Compute Savings Plans aplican a cualquier instancia, familia, región, SO y también a Fargate y Lambda.
- **Reserved Instances:** descuento por compromiso de capacidad específica (menos flexible que Savings Plans).
- **Spot Instances:** precio basado en oferta y demanda, hasta 90 % de descuento, con riesgo de interrupción.

## 5. Requisitos

- Selección de tipo de instancia (vCPU, memoria, almacenamiento, red).
- Amazon Machine Image (AMI) con el sistema operativo deseado (Amazon Linux, Ubuntu, RHEL, Windows, etc.).
- Par de claves SSH para acceso (opcional si se usa Systems Manager o contenedores).
- VPC, subnets y security groups para aislamiento de red.
- Rol de IAM para la instancia si necesita acceder a otros servicios de AWS.
- Amazon EBS para almacenamiento de arranque y datos adicionales.
- Para alta disponibilidad: múltiples instancias en distintas Availability Zones y un Load Balancer.

## 6. Consideraciones para AllpaOrigen

Ventaja: control total del entorno, posibilidad de usar instancias reservadas para reducir costos en servicios siempre encendidos (auth-service, exped-service). Desventaja: carga operativa alta (parcheo de SO, gestión de Docker, actualizaciones de seguridad, escalado manual). Para un trabajo universitario, EC2 sirve como línea base de costo mínimo teórico, pero suele ser la menos recomendada para producción por el tiempo de administración que exige frente a Fargate o Amplify.

## 7. Referencia

Página oficial: https://aws.amazon.com/ec2/pricing/
Documentación: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-purchasing-options.html