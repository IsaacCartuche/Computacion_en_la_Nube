# Amazon RDS para PostgreSQL - Ficha técnica especializada

## 1. Qué es el servicio

Amazon Relational Database Service (RDS) es un servicio de bases de datos relacionales gestionado que automatiza tareas como aprovisionamiento, parcheo, copias de seguridad, restauración y escalado. Soporta varios motores, incluido PostgreSQL. El usuario elige la clase de instancia, el almacenamiento, la implementación (Single-AZ o Multi-AZ) y la región.

En el proyecto AllpaOrigen, RDS para PostgreSQL es el candidato recomendado para alojar las cuatro bases de datos del núcleo EUDR: auth, exped, diagnostico y supplier, cada una con su propio usuario y credenciales. Para diagnostico-service se debe habilitar la extensión PostGIS para soportar geometrías y productos aéreos.

## 2. Mejor forma de aprovecharlo en el proyecto

- Crear instancias de RDS separadas por base de datos (auth, exped, diagnostico, supplier) o una instancia con múltiples bases lógicas y credenciales separadas, según el presupuesto y la política de aislamiento.
- Habilitar PostGIS en la instancia de diagnostico-service para soportar geometrías, productos GeoTIFF/COG y monitoreo aéreo.
- Usar implementación Multi-AZ para alta disponibilidad en producción (duplica el costo de instancia y almacenamiento, pero brinda failover automático).
- Usar almacenamiento gp3 (General Purpose SSD) por defecto; aprovisionar IOPS adicionales solo si el rendimiento lo requiere.
- Configurar copias de seguridad automáticas con retención de 1 a 35 días; el almacenamiento de backup es gratuito hasta el 100 % del almacenamiento total de las bases de datos en la región.
- Usar Amazon RDS Proxy si se necesita gestionar muchas conexiones desde funciones Lambda o contenedores escalables.
- Nunca usar el usuario maestro para las aplicaciones; crear usuarios con privilegios mínimos por servicio.
- Configurar seguridad de red: security groups que permitan acceso solo desde los subnets de los servicios backend.

## 3. Costos y modos de pago (us-east-1, referencia)

RDS se cobra por horas de instancia, almacenamiento provisionado (GB-mes), IOPS y throughput adicionales, almacenamiento de backup más allá de la gratuita, y transferencia de datos.

| Concepto | Single-AZ | Multi-AZ |
|---|---|---|
| db.t4g.micro (2 vCPU, 1 GB) | ~$0.016 por hora (~$11.68/mes) | ~$23.36/mes |
| db.t4g.small (2 vCPU, 2 GB) | ~$0.032 por hora (~$23.36/mes) | ~$47.45/mes |
| db.t4g.medium (2 vCPU, 4 GB) | ~$0.065 por hora (~$47.45/mes) | ~$94.17/mes |
| db.m7g.large (2 vCPU, 8 GB) | ~$0.168 por hora (~$122.64/mes) | ~$246.01/mes |
| db.r7g.large (2 vCPU, 16 GB) | ~$0.239 por hora (~$174.47/mes) | ~$348.94/mes |
| Almacenamiento gp3 | $0.115 por GB-mes | $0.23 por GB-mes |
| Almacenamiento gp2 | $0.115 por GB-mes | $0.23 por GB-mes |
| Almacenamiento io1 y io2 | $0.125 por GB-mes | $0.25 por GB-mes |
| IOPS sobre línea base gp3 | $0.02 por IOPS-mes | $0.04 por IOPS-mes |
| IOPS provisionados (io1, io2) | $0.10 por IOPS-mes | $0.20 por IOPS-mes |
| Throughput adicional gp3 | $0.08 por MiB/s-mes | $0.16 por MiB/s-mes |
| Almacenamiento de backup excedente | $0.095 por GB-mes | $0.095 por GB-mes |

La facturación de instancia es por hora (o por segundo después de un cambio de estado, con mínimo de 10 minutos). Multi-AZ duplica aproximadamente el costo de la base de datos porque incluye una instancia en espera en otra zona de disponibilidad.

### Tipos de almacenamiento

| Tipo | Uso recomendado | Características |
|---|---|---|
| gp3 | Carga general, opción por defecto | 3,000 IOPS y 125 MiB/s de baseline para volúmenes < 400 GiB; IOPS y throughput personalizables |
| gp2 | Generación anterior | 3 IOPS por GiB de baseline, burst hasta 3,000 IOPS |
| io1 / io2 Block Express | Cargas I/O intensivas y sensibles a latencia | Hasta 256,000 IOPS, sub-milisegundo de latencia |

### Opciones de alta disponibilidad

| Despliegue | Multiplicador de cómputo | Multiplicador de almacenamiento | Caso de uso |
|---|---|---|---|
| Single-AZ | 1.0x | 1.0x | Dev, staging, bajo riesgo |
| Multi-AZ (1 standby) | 2.0x | 2.0x | Producción con alta disponibilidad |
| Multi-AZ DB Cluster (2 standbys) | ~3.0x | Específico de clúster | HA más escalado de lectura |
| Single-AZ + 1 read replica | 2.0x | 2.0x | Escalado de lectura sin HA |

## 4. Planes de pago

- **On-Demand:** pago por hora, sin compromiso, máxima flexibilidad.
- **Reserved Instances:** descuento por compromiso de 1 o 3 años (menos común ahora en favor de Savings Plans).
- **Database Savings Plans:** compromiso de gasto por hora para RDS, Aurora, DynamoDB, ElastiCache y más, con descuentos hasta el 35 %.

## 5. Requisitos

- Selección de motor (PostgreSQL) y versión.
- Clase de instancia (db.t4g, db.m7g, db.r7g, etc.).
- Tipo y tamaño de almacenamiento (gp2, gp3, io1, io2).
- Implementación Single-AZ o Multi-AZ.
- VPC, subnets y security groups de base de datos.
- Nombre de usuario maestro y contraseña (o autenticación IAM).
- Grupo de parámetros y grupo de opciones personalizados si se requiere (por ejemplo, para habilitar PostGIS).
- Plan de copias de seguridad y retención.

## 6. Consideraciones para AllpaOrigen

Ventaja: base de datos gestionada, backups automáticos, parcheo y failover sin intervención manual; PostGIS disponible para diagnostico-service. Desventaja: el costo de instancia es constante aunque la base tenga poca actividad (a diferencia de Aurora Serverless que escala a cero). Para un entorno de desarrollo o pruebas, db.t4g.micro o db.t4g.small Single-AZ pueden ser suficientes; para producción, se recomienda al menos db.t4g.medium o db.m7g.large Multi-AZ.

## 7. Referencia

Página oficial: https://aws.amazon.com/rds/postgresql/pricing/
Documentación: https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/