# AWS Secrets Manager - Ficha técnica especializada

## 1. Qué es el servicio

AWS Secrets Manager es un servicio de gestión de secretos que permite almacenar, recuperar y rotar credenciales de bases de datos, claves de API, tokens de OAuth y otros secretos de forma segura. Ofrece cifrado en reposo con AWS KMS, rotación automática de contraseñas de bases de datos, control de acceso granular y auditoría.

En el proyecto AllpaOrigen, Secrets Manager es el lugar recomendado para almacenar las variables críticas identificadas en la documentación: SECRET_KEY, INTERNAL_API_KEY, DATABASE_URL de cada servicio, RELAYER_PRIVATE_KEY, POLYGON_PRIVATE_KEY, claves de IA (GEMINI_API_KEY, ANTHROPIC_API_KEY), RESEND_API_KEY y credenciales de Cloudinary. Especialmente importante: la clave del relayer blockchain nunca debe incluirse en el FrontEnd ni en variables expuestas al navegador.

## 2. Mejor forma de aprovecharlo en el proyecto

- Almacenar cada secreto como un elemento independiente en Secrets Manager (por ejemplo, uno para DATABASE_URL de auth, otro para RELAYER_PRIVATE_KEY).
- Configurar rotación automática para contraseñas de bases de datos de RDS si se requiere cumplimiento de seguridad.
- Usar el AWS Parameters and Secrets Lambda extension o cachear los valores en el entorno de ejecución de Lambda para evitar llamar a GetSecretValue en cada invocación y reducir el costo de llamadas a API.
- Conceder permisos de IAM mínimos: solo los servicios que necesiten un secreto deben poder leerlo (por ejemplo, exped-service lee DATABASE_URL de exped, auth-service lee RELAYER_PRIVATE_KEY).
- Nunca almacenar secretos en variables de entorno del frontend, en el código fuente ni en repositorios públicos.
- Para configuración no sensible (endpoints públicos, URLs de sitio), considerar Parameter Store en lugar de Secrets Manager para ahorrar costos.

## 3. Costos y modos de pago (us-east-1, referencia)

Secrets Manager se cobra por secreto almacenado al mes y por llamadas a API. No hay cuota mínima ni compromiso.

| Concepto | Precio (us-east-1) |
|---|---|
| Secreto almacenado | $0.40 por secreto al mes (prorrateado por hora si se almacena menos de un mes) |
| Llamadas a API | $0.05 por cada 10,000 llamadas |
| Secreto replicado en otra región | Se factura como un secreto separado |
| AWS KMS (clave administrada aws/secretsmanager) | Sin cargo por la clave; las llamadas a KMS se cobran aparte según su precio |
| Clave KMS administrada por el cliente | $1 por mes por clave, prorrateado (según AWS KMS) |
| Rotación mediante función Lambda | Se cobra a la tarifa de Lambda |
| Creación de nuevas versiones por rotación | Sin cargo adicional |

Ejemplos de AWS:
- 15 secretos y 4,040 llamadas al mes: $6.00 + $0.02 = $6.02 al mes.
- 1,500 secretos y 900,000 llamadas al mes: $600.00 + $4.50 = $604.50 al mes.

### Replicación de secretos entre regiones

Los secretos replicados se facturan como secretos separados en cada región. La replicación entre cuentas requiere una clave KMS administrada por el cliente (no se puede usar la clave gestionada por AWS `aws/secretsmanager`). La replicación es asíncrona y eventualmente consistente.

## 4. Planes de pago

- **Pago por uso (Pay-as-you-go):** se paga por número de secretos y número de llamadas a API, sin cuota mensual ni compromiso de permanencia.
- No existen planes de suscripción fija; el costo escala con la cantidad de secretos y la frecuencia de acceso.

## 5. Requisitos

- Crear un secreto en Secrets Manager con el valor (texto plano, clave-valor JSON o binario).
- Clave de cifrado: AWS gestionada (aws/secretsmanager, sin costo adicional por la clave) o cliente gestionada (con costo de KMS).
- Políticas de IAM que permitan secretsmanager:GetSecretValue a los roles o servicios que consuman el secreto.
- Opcionalmente: reglas de rotación y función de Lambda para rotación automática de credenciales de base de datos.

## 6. Consideraciones para AllpaOrigen

Ventaja: centraliza y protege las credenciales del núcleo EUDR, evita que secretos viajen en código o variables de entorno expuestas, y permite rotación de claves. Desventaja: a $0.40 por secreto al mes, almacenar muchos secretos (uno por variable por servicio) puede sumar varios dólares mensuales; además, llamar a GetSecretValue en cada ejecución de Lambda sin caché encarece rápidamente la factura. Para variables no sensibles, Parameter Store es gratuito y es una alternativa más económica.

## 7. Referencia

Página oficial: https://aws.amazon.com/secrets-manager/pricing/
Documentación: https://docs.aws.amazon.com/secrets-manager/latest/userguide/