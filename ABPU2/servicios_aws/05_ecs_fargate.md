# Amazon ECS con AWS Fargate - Ficha técnica especializada

## 1. Qué es el servicio

Amazon Elastic Container Service (ECS) es un servicio de orquestación de contenedores de AWS. AWS Fargate es el motor sin servidor de ECS que permite ejecutar contenedores sin administrar clústeres de instancias EC2. El usuario define la CPU y la memoria que solicita cada tarea (task), y Fargate se encarga de la infraestructura subyacente. Se paga por segundo por los recursos solicitados, con un mínimo de un minuto.

En el proyecto AllpaOrigen, ECS Fargate es candidato para ejecutar los microservicios FastAPI ya contenedorizados (auth-service, exped-service, diagnostico-service, supplier-service, sender-service, anchor-worker), ofreciendo una migración de bajo riesgo desde el entorno Docker Compose local.

## 2. Mejor forma de aprovecharlo en el proyecto

- Empaquetar cada microservicio FastAPI en su propia imagen Docker y definir una tarea de ECS por servicio.
- Asignar vCPU y memoria según las necesidades reales (por ejemplo, auth-service con 0.5 vCPU y 1 GB; diagnostico-service con 2 vCPU y 8 GB por el uso de PostGIS y archivos raster).
- Exponer los servicios mediante un Application Load Balancer (ALB) con servicio ECS y service discovery.
- Usar Fargate Spot para cargas tolerantes a interrupciones (procesamiento por lotes, workers no críticos) con hasta un 70 % de descuento.
- Usar Amazon EFS o Amazon S3 para almacenamiento compartido y persistente, ya que el almacenamiento efímero de Fargate es limitado (20 GB incluidos, sobre eso se cobra extra).
- Para diagnostico-service, asegurar que la tarea tenga suficiente memoria y almacenamiento para GeoTIFF y COG, y usar S3 para los archivos finales.
- Configurar log driver de CloudWatch para centralizar logs.
- Usar imágenes ARM64 (Graviton) para obtener aproximadamente un 20 % de descuento en vCPU y memoria.

## 3. Costos y modos de pago (us-east-1, referencia)

Fargate se cobra por vCPU-hora y GB de memoria por hora, por segundo, desde que se inicia la descarga de la imagen hasta que la tarea termina, con un mínimo de un minuto (Linux). No hay cargo separado por el plano de control de ECS.

| Concepto | Linux x86 | Linux ARM (Graviton) | Windows x86 |
|---|---|---|---|
| vCPU por hora | $0.04048 | $0.03238 (20 % menos) | $0.046552 |
| Memoria por GB-hora | $0.004445 | $0.00356 | $0.00511175 |
| Licencia Windows por vCPU-hora | No aplica | No aplica | $0.046 |
| Almacenamiento efímero sobre 20 GB | $0.000111 por GB-hora | $0.000111 por GB-hora | $0.000111 por GB-hora |
| Mínimo por tarea | 1 minuto | 1 minuto | 5 minutos |

Cada tarea recibe 20 GB de almacenamiento efímero sin cargo adicional. Se puede expandir hasta 200 GB en ECS, pagando solo el exceso sobre 20 GB.

Ejemplos de tarea corriendo todo el mes (730 horas, us-east-1, Linux x86):
- 0.25 vCPU, 0.5 GB: ~$9.01 al mes
- 1 vCPU, 2 GB: ~$36.04 al mes
- 2 vCPU, 4 GB: ~$72.08 al mes
- 4 vCPU, 16 GB: ~$170.12 al mes

Fargate Spot ofrece hasta un 70 % de descuento sobre el precio regular. Los precios de Spot se ajustan gradualmente según oferta y demanda.

Savings Plans (Compute) pueden aplicar a Fargate con descuentos similares a EC2 (hasta 66 % con compromiso de 1 o 3 años).

## 4. Planes de pago

- **Pago por uso (On-Demand):** se paga por vCPU y memoria solicitados, por segundo, sin compromisos.
- **Fargate Spot:** capacidad interrumpible con hasta 70 % de descuento, para tareas tolerantes a fallos.
- **Compute Savings Plans:** compromiso de gasto por hora durante 1 o 3 años, con descuentos aplicables también a Fargate.

## 5. Requisitos

- Imagen Docker de cada servicio almacenada en Amazon ECR o un registro de contenedores compatible.
- Definición de tarea de ECS con familia, CPU, memoria, contenedores, puertos y variables de entorno.
- Clúster de ECS con proveedor de capacidad Fargate.
- Security groups y subnets para las tareas.
- Application Load Balancer o Network Load Balancer para exponer los servicios.
- Rol de IAM para ejecución de tareas y rol de IAM para las tareas (task role).
- Para almacenamiento persistente: Amazon EFS o Amazon S3 (Fargate no tiene almacenamiento de bloques persistente nativo más allá del efímero).

## 6. Consideraciones para AllpaOrigen

Ventaja: migración sencilla desde Docker Compose, no hay que administrar instancias EC2, escalado automático y costo predecible para servicios siempre encendidos. Desventaja: se paga por los recursos solicitados aunque no se usen al 100 %; para cargas muy esporádicas, Lambda puede ser más barato. Diagnostico-service es un buen candidato para Fargate por su necesidad de procesar archivos grandes y mantener conexiones, algo difícil en Lambda.

## 7. Referencia

Página oficial: https://aws.amazon.com/fargate/pricing/
Documentación: https://aws.amazon.com/ecs/pricing/