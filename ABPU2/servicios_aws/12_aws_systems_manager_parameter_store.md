# AWS Systems Manager Parameter Store - Ficha técnica especializada

## 1. Qué es el servicio

AWS Systems Manager Parameter Store es un servicio de almacenamiento jerárquico para datos de configuración y gestión de secretos. Permite guardar pares clave-valor (llamados parámetros) de forma centralizada y segura. Ofrece dos niveles: estándar (gratis para almacenamiento y llamadas a API con rendimiento estándar) y avanzado (pago por parámetro y por llamadas a API con alto rendimiento).

En el proyecto AllpaOrigen, Parameter Store es adecuado para variables de configuración no sensibles o de baja criticidad: URLs públicas (PUBLIC_API_URL, PUBLIC_SITE_URL, PUBLIC_CHAIN_ID, PUBLIC_RPC_URL), puntos finales de Firebase y Supabase, CORS_ORIGINS, FRONTEND_URL y otros ajustes que no sean secretos. Para credenciales reales (contraseñas de base de datos, claves de Polygon, claves de IA), se recomienda Secrets Manager en su lugar.

## 2. Mejor forma de aprovecharlo en el proyecto

- Usar parámetros estándar para configuración pública y no sensible (puede haber hasta 10,000 parámetros estándar por cuenta y región, con valores de hasta 4 KB).
- Usar parámetros avanzados solo si se requieren valores mayores a 4 KB (hasta 8 KB), políticas de expiración, uso compartido entre cuentas o más de 10,000 parámetros (hasta 100,000 por cuenta y región).
- Hacer que los servicios backend (auth-service, exped-service, etc.) recuperen su configuración al iniciar desde Parameter Store mediante el SDK de AWS.
- Habilitar cifrado con AWS KMS para parámetros del tipo SecureString si se almacenan valores sensibles (aunque Secrets Manager sigue siendo preferible para secretos con rotación).
- Usar versionado y validación por tipo de dato para evitar errores de configuración al desplegar nuevas versiones.
- No almacenar INTERNAL_API_KEY, DATABASE_URL con credenciales, ni claves de Polygon en Parameter Store estándar; esos van a Secrets Manager.

## 3. Costos y modos de pago (us-east-1, referencia)

| Concepto | Nivel estándar | Nivel avanzado |
|---|---|---|
| Almacenamiento de parámetros | Sin cargo adicional | $0.05 por parámetro al mes (prorrateado por hora) |
| Llamadas a API, rendimiento estándar | Sin cargo adicional | $0.05 por cada 10,000 interacciones |
| Llamadas a API, alto rendimiento (High Throughput) | $0.05 por cada 10,000 interacciones | $0.05 por cada 10,000 interacciones |
| AWS KMS (clave administrada aws/ssm) | Sin cargo por la clave | Sin cargo por la clave |

Una interacción de API se cuenta por parámetro: una solicitud GetParameters que devuelve 10 parámetros cuenta como 10 interacciones.

### Límites de rendimiento (TPS)

| API | Rendimiento estándar | Alto rendimiento |
|---|---|---|
| GetParameter, GetParameters, GetParametersByPath | 40 TPS (combinado) | GetParameter: 10,000 TPS; GetParameters: 1,000 TPS; GetParametersByPath: 500 TPS |
| PutParameter | 3 TPS | 50 TPS |
| DeleteParameter | 3 TPS | 50 TPS |
| DescribeParameters | 10 TPS | 100 TPS |

Ejemplo: 500 parámetros avanzados y 3.6 millones de interacciones al mes con alto rendimiento: $25.00 por parámetros + $18.00 por API = $43.00 al mes.

## 4. Planes de pago

- **Nivel estándar:** almacenamiento y llamadas a API sin cargo adicional (con límites de rendimiento por defecto).
- **Nivel avanzado:** pago por parámetro almacenado al mes y por llamadas a API.
- **Alto rendimiento (High Throughput):** costo adicional por llamadas a API para cargas de lectura frecuentes o a gran escala.

## 5. Requisitos

- Crear parámetros con nombres jerárquicos (por ejemplo, /allpaorigen/auth/database_url).
- Seleccionar el tipo: String, StringList o SecureString (cifrado con KMS).
- Políticas de IAM que permiten ssm:GetParameter, ssm:GetParameters o ssm:GetParametersByPath a los servicios que consuman la configuración.
- Para alto rendimiento: habilitar el modo de alto rendimiento en la cuenta si se esperan muchas solicitudes por segundo.
- Para parámetros avanzados: aceptar que no se pueden degradar a estándar después de crearlos (solo se pueden actualizar o eliminar).

## 6. Consideraciones para AllpaOrigen

Ventaja: almacena configuración de forma gratuita en el nivel estándar, reduce la necesidad de reimplementar servicios al cambiar URLs o ajustes, y se integra con IAM para control de acceso. Desventaja: no ofrece rotación automática de credenciales ni auditoría tan detallada como Secrets Manager; por eso no debe usarse para guardar contraseñas de bases de datos ni claves privadas de Polygon. En el proyecto, se puede usar una estrategia híbrida: Parameter Store para configuración pública y Secrets Manager para credenciales y secretos.

## 7. Referencia

Página oficial: https://aws.amazon.com/systems-manager/pricing/
Documentación: https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-parameter-store.html