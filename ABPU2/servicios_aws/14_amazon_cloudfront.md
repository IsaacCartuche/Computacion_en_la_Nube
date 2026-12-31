# Amazon CloudFront - Ficha técnica especializada

## 1. Qué es el servicio

Amazon CloudFront es una red de entrega de contenido (CDN) de AWS que almacena en caché contenido estático y dinámico en ubicaciones perimetrales (edge locations) alrededor del mundo para reducir la latencia y descargar carga del origen. Puede entregar contenido desde buckets de S3, balanceadores de carga, instancias EC2 o cualquier origen HTTP personalizado. Soporta HTTP y HTTPS, funciones de borde (CloudFront Functions), invalidaciones de caché y certificados SSL personalizados.

En el proyecto AllpaOrigen, CloudFront es candidato para distribuir el frontend si se aloja en un bucket S3 o detrás de un ALB/EC2, para entregar archivos públicos de lotes desde S3 con baja latencia, y para poner una capa de caché delante de las APIs si se requiere. También puede usarse frente a Amplify Hosting, aunque Amplify ya incluye entrega mediante CDN integrada.

## 2. Mejor forma de aprovecharlo en el proyecto

- Usar CloudFront como distribución delante de un bucket S3 con archivos públicos de lotes y documentos no sensibles, para servir contenido con baja latencia a usuarios en distintas regiones.
- Colocar CloudFront delante de un ALB o de instancias EC2 si se quiere caché de respuesta para endpoints de lectura frecuente del frontend.
- Usar CloudFront Functions para transformaciones ligeras de solicitud y respuesta (por ejemplo, agregar encabezados de seguridad o reescribir URLs) con bajo costo.
- Usar Lambda@Edge solo para lógica compleja que requiera llamadas de red o procesamiento más pesado en el borde (costo mayor que CloudFront Functions).
- Configurar comportamientos de caché diferenciados: contenido estático con caché larga, contenido dinámico con caché corta o sin caché.
- Habilitar HTTPS con certificado de AWS Certificate Manager (gratuito para certificados públicos en CloudFront).
- Configurar invalidaciones de caché (primeras 1,000 rutas al mes gratuitas) cuando se actualice contenido estático.
- Usar Origin Shield como capa de caché adicional en una región de AWS si el origen recibe muchas solicitudes repetidas.
- No usar CloudFront como única capa de seguridad; combinar con AWS WAF si se requiere protección contra amenazas web.

## 3. Costos y modos de pago (referencia, espectadores en Estados Unidos / Canadá / México)

CloudFront se paga por transferencia de datos desde los bordes a los espectadores (por GB) y por solicitudes HTTP/HTTPS (por cada 10,000 solicitudes). Las tarifas varían por región geográfica del espectador.

| Concepto | Tarifa (EE. UU., México, Canadá) |
|---|---|
| Transferencia de datos salida a internet, primeros 1 TB al mes | Gratis |
| Transferencia de datos salida, siguientes 9 TB | $0.085 por GB |
| Transferencia de datos salida, siguientes 40 TB | $0.080 por GB |
| Solicitudes HTTPS (por cada 10,000) | $0.0100 después de 10 millones gratis al mes |
| Solicitudes HTTP (por cada 10,000) | $0.0075 después de 10 millones gratis al mes |
| Transferencia de datos al origen (escrituras POST, PUT, etc.) | $0.020 por GB |
| Invalidaciones de caché (más de 1,000 rutas al mes) | $0.005 por ruta |
| CloudFront Functions | $0.10 por millón de invocaciones (primeros 2 millones gratis) |
| Lambda@Edge (solicitudes) | $0.60 por millón de solicitudes |
| Lambda@Edge (duración) | $0.00005001 por GB-segundo |
| Origin Shield (solicitudes) | $0.0075 por cada 10,000 solicitudes (EE. UU.) |

Nivel gratuito: 1 TB de transferencia de datos y 10 millones de solicitudes HTTP/HTTPS al mes, siempre gratis.

Para otras regiones, las tarifas de transferencia son más altas (por ejemplo, Asia Pacífico comienza en $0.120 por GB para los primeros 10 TB; América del Sur en $0.110 por GB).

### Price Classes (clases de precio)

| Clase | Regiones incluidas |
|---|---|
| Price Class 100 | EE. UU., Canadá, México, Europa, Israel, Türkiye |
| Price Class 200 | Price Class 100 + Asia Pacífico (excepto algunas), Sudáfrica, Kenia, Nigeria, Egipto, Medio Oriente |
| Price Class All | Todas las regiones incluidas arriba |

## 4. Planes de pago

- **Pago por uso (Pay-as-you-go):** se paga por GB transferido y por cada 10,000 solicitudes, sin compromisos. Es el modelo predeterminado.
- **Planos de tarifa plana (opcionales, desde 2025):** AWS ofrece planes Flat Rate con precios fijos mensuales (por ejemplo, Free, Pro, Business, Premium) que incluyen paquetes de transferencia y solicitudes. Estos pueden ser convenientes para volúmenes predecibles y altos.

## 5. Requisitos

- Origen configurado: bucket de S3, ALB, instancia EC2 o dominio personalizado.
- Distribución de CloudFront con comportamientos de caché y orígenes definidos.
- Nombre de dominio (opcional) con certificado de ACM para HTTPS personalizado.
- Políticas de caché y TTL definidos por tipo de contenido.
- Para contenido privado: firmas de URL o cookies firmadas, o origen con control de acceso (Origin Access Control para S3).

## 6. Consideraciones para AllpaOrigen

Ventaja: reduce la latencia para usuarios distribuidos geográficamente, descarga tráfico del origen y ofrece certificados SSL gratuitos. Riesgo: si ya se usa Amplify Hosting para el frontend, añadir CloudFront puede ser redundante y duplicar costos de entrega. CloudFront es más relevante si el frontend o los archivos públicos se sirven desde S3 o EC2, no si todo el frontend está en Amplify.

## 7. Referencia

Página oficial: https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/
Documentación: https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/