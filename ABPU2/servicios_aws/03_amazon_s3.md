# Amazon S3 - Ficha técnica especializada

## 1. Qué es el servicio

Amazon Simple Storage Service (S3) es un servicio de almacenamiento de objetos escalable, duradero y de alta disponibilidad. Se organiza en buckets y objetos, y se paga por almacenamiento, solicitudes y transferencia de datos. S3 ofrece múltiples clases de almacenamiento según la frecuencia de acceso y el tiempo de retención.

En el proyecto AllpaOrigen, S3 es el reemplazo recomendado para el almacenamiento local efímero de Docker y para Cloudinary. Sirve para guardar documentos privados, productos aéreos, GeoTIFF, COG, informes y datos públicos de lotes mediante IPFS/Pinata. Resuelve el riesgo de pérdida de archivos detectado en la documentación del proyecto al usar disco efímero.

## 2. Mejor forma de aprovecharlo en el proyecto

- Usar S3 Standard para documentos y archivos de acceso frecuente (documentos de expedientes, informes, productos aéreos recientes).
- Usar S3 Intelligent-Tiering para archivos con patrones de acceso impredecibles (GeoTIFF y COG antiguos, estudios de laboratorio, archivos M3).
- Usar S3 Standard-IA o S3 One Zone-IA para copias de seguridad y archivos de acceso infrecuente con requisitos de durabilidad.
- Usar S3 Glacier Flexible Retrieval o Deep Archive para backups a largo plazo y auditoría blockchain que no se necesiten con urgencia.
- Configurar políticas de ciclo de vida para mover objetos automáticamente entre clases y reducir costos.
- Usar buckets privados para documentos sensibles y buckets públicos con CloudFront para distribución de datos públicos de lotes.
- Habilitar versionado y bloqueo de acceso público por defecto (S3 Block Public Access).
- Nunca almacenar secretos, claves privadas ni credenciales en S3; usar Secrets Manager o Parameter Store para eso.
- Para acelerar subidas desde usuarios geográficamente dispersos, considerar S3 Transfer Acceleration (se paga por transferencia acelerada adicional a la transferencia de datos estándar).

## 3. Costos y modos de pago (us-east-1, referencia)

S3 se cobra por almacenamiento (GB-mes), solicitudes (por 1,000), recuperación de datos (según clase) y transferencia de datos salida a internet.

| Concepto | S3 Standard | S3 Intelligent-Tiering | S3 Standard-IA | S3 Glacier Deep Archive |
|---|---|---|---|---|
| Almacenamiento (por GB-mes) | $0.023 (primeros 50 TB) | $0.023 frecuente / $0.0125 poco frecuente / $0.004 archivo instantáneo | $0.0125 | $0.00099 |
| PUT, COPY, POST, LIST (por 1,000) | $0.005 | $0.005 | $0.01 | $0.05 |
| GET y otros (por 1,000) | $0.0004 | $0.0004 | $0.001 | $0.0004 |
| Recuperación por GB | No aplica | No aplica | $0.01 | No aplica (restauración lenta) |
| Duración mínima de almacenamiento | Ninguna | Ninguna | 30 días | 180 días |
| Tamaño mínimo de objeto | Ninguno | 128 KB para auto-tiering | 128 KB | 128 KB |

### S3 Transfer Acceleration

| Concepto | Precio (por GB) |
|---|---|
| Transferencia IN acelerada (EE. UU., Europa, Japón) | $0.04 por GB |
| Transferencia IN acelerada (otras regiones) | $0.08 por GB |
| Transferencia OUT acelerada (cualquier borde) | $0.04 por GB |
| Transferencia entre regiones acelerada | $0.04 por GB |

### S3 Batch Operations

| Concepto | Precio |
|---|---|
| Cargo por trabajo (job) | $0.25 por trabajo |
| Cargo por objeto procesado | $1.00 por millón de objetos |

Datos adicionales:
- Intelligent-Tiering cobra $0.0025 por 1,000 objetos monitorizados al mes.
- DELETE y CANCEL son gratis.
- Transferencia de datos salida a internet: primeros 100 GB al mes gratis (agregado entre servicios de AWS), luego aproximadamente $0.09 por GB en us-east-1 (primeros 10 TB).
- Transferencia entre S3 y servicios de AWS en la misma región: gratis.

## 4. Planes de pago

- **Pago por uso (Pay-as-you-go):** sin cuota mensual, sin compromiso. Se paga por GB almacenado, solicitudes realizadas y datos transferidos.
- **No existe plan de suscripción fija para S3;** los descuentos se obtienen por volumen de almacenamiento y por usar clases de almacenamiento más frías.

## 5. Requisitos

- Bucket S3 con nombre único globalmente.
- Región de AWS donde se creará el bucket.
- Políticas de bucket y ACLs para controlar acceso público o privado.
- Roles de IAM con permisos s3:GetObject, s3:PutObject, s3:DeleteObject, etc., para los servicios que consuman el bucket.
- Opcionalmente: CloudFront para entrega con bajo latency y SSL, S3 Batch Operations para tareas masivas, S3 Inventory para auditoría.

## 6. Consideraciones para AllpaOrigen

Ventaja: elimina el riesgo de disco efímero, ofrece durabilidad de 99.999999999 % y permite políticas de ciclo de vida para controlar costos. Riesgo: las solicitudes PUT son 12.5 veces más caras que las GET en S3 Standard; si la aplicación sube muchos archivos pequeños, el costo de solicitudes puede ser relevante. Para archivos raster grandes (GeoTIFF/COG), Intelligent-Tiering es una opción segura si el patrón de acceso es desconocido.

## 7. Referencia

Página oficial: https://aws.amazon.com/s3/pricing/
Documentación: https://docs.aws.amazon.com/AmazonS3/latest/userguide/