# AWS Lambda - Ficha técnica especializada

## 1. Qué es el servicio

AWS Lambda es un servicio de computación serverless que ejecuta código en respuesta a eventos sin necesidad de aprovisionar ni administrar servidores. El usuario sube el código (función) y Lambda se encarga de ejecutarlo, escalarlo y mantenerlo. Se paga solo por el tiempo de cómputo consumido. Sigue un modelo de funciones como servicio (FaaS) y se integra con más de 200 servicios de AWS.

En el proyecto AllpaOrigen, Lambda es candidato para reempaquetar los microservicios FastAPI del núcleo (auth-service, exped-service, diagnostico-service, supplier-service, sender-service) como funciones expuestas a través de Amazon API Gateway, dentro de la arquitectura totalmente serverless. También puede usarse para tareas aisladas como el worker de anclajes (anchor-worker) si se adapta a un modelo de invocación esporádica, aunque su naturaleza de conexión larga con Polygon lo hace menos idóneo.

## 2. Mejor forma de aprovecharlo en el proyecto

- Exponer cada microservicio FastAPI como una función Lambda detrás de Amazon API Gateway (HTTP API para menor costo).
- Asignar memoria adecuada (de 128 MB a 10 GB) para obtener CPU proporcional; funciones más rápidas y con menos memoria cuestan menos.
- Usar arquitectura Graviton (ARM64) para obtener aproximadamente un 20 % de descuento en duración y concurrencia provista.
- Evitar invocar Secrets Manager en cada ejecución de Lambda; usar el AWS Parameters and Secrets Lambda extension o cachear el valor en el entorno de ejecución para reducir llamadas a API.
- Usar concurrencia provista solo si se requiere latencia predecible; de lo contrario, la concurrencia bajo demanda es más económica para cargas esporádicas.
- No usar Lambda para procesos que requieran conexiones permanentes largas (como anchor-worker con WebSocket o streaming a Polygon) ni para cargas de CPU intensiva sostenida (procesamiento de GeoTIFF/COG en diagnostico-service), ya que el costo por GB-segundo supera al de un contenedor Fargate siempre encendido.

## 3. Costos y modos de pago (us-east-1, referencia)

Lambda se cobra en dos partes principales: número de solicitudes y duración, medida en GB-segundos (memoria asignada × tiempo de ejecución). No hay cuota mínima ni compromiso.

### Event Functions (bajo demanda)

| Concepto | Precio (x86) | Precio (ARM/Graviton) | Nivel gratuito (siempre gratis) |
|---|---|---|---|
| Solicitudes | $0.20 por 1 millón | $0.20 por 1 millón | 1 millón de solicitudes al mes |
| Duración | $0.0000166667 por GB-segundo | $0.0000133334 por GB-segundo | 400,000 GB-segundos al mes |
| Duración mínima | 1 ms | 1 ms | - |
| Memoria configurable | 128 MB a 10,240 MB | 128 MB a 10,240 MB | - |
| Tiempo de ejecución máximo | 15 minutos | 15 minutos | - |

### Almacenamiento efímero (ephemeral storage, /tmp)

| Concepto | Precio | Nota |
|---|---|---|
| Almacenamiento incluido | 512 MB | Sin costo adicional por función |
| Almacenamiento adicional | $0.0000000309 por GB-segundo | Configurable de 512 MB a 10 GB, en incrementos de 1 MB |

### Concurrencia provista (Provisioned Concurrency)

| Concepto | Precio (x86) | Nota |
|---|---|---|
| Concurrencia provista | $0.0000041667 por GB-segundo | Se cobra desde que se habilita hasta que se deshabilita, redondeado a 5 minutos |
| Duración mientras provista está activa | $0.0000097222 por GB-segundo | Tarifa reducida mientras la concurrencia provista está activa |
| Solicitudes mientras provista está activa | $0.20 por 1 millón | Mismo precio que bajo demanda |

El nivel gratuito de Lambda NO se aplica a funciones con concurrencia provista.

Descuentos por compromiso:
- Compute Savings Plan (sin pago por adelantado): 11.8 % de descuento en x86, 12.3 % en ARM, por compromiso de 1 o 3 años.
- Compute Savings Plan (pago total por adelantado): 17.2 % en x86, 16.8 % en ARM.
- Nivel de duración 2: 10 % de descuento en duración por encima de 6 mil millones de GB-segundos al mes (x86).
- Nivel de duración 3: 20 % de descuento en duración por encima de 15 mil millones de GB-segundos al mes (x86).

Ejemplo: una función de 1,024 MB que tarda 100 ms cuesta aproximadamente $0.00000167 por invocación en x86. Un millón de invocaciones de ese tipo cuestan $1.87 en x86 y $1.53 en ARM, antes del nivel gratuito.

## 4. Planes de pago

- **Siempre gratis (Always Free):** 1 millón de solicitudes y 400,000 GB-segundos de cómputo al mes, sin fecha de finalización. No aplica a funciones con concurrencia provista.
- **Pago por uso (On-Demand):** se paga por solicitud y por GB-segundo de duración.
- **Compute Savings Plan:** compromiso de gasto por hora durante 1 o 3 años, con descuentos de hasta el 17.2 % (x86) aplicables también a Fargate y Lambda.

## 5. Requisitos

- Código de la función en un lenguaje compatible (Python, Node.js, Java, Go, Ruby, C#, PowerShell, Rust).
- Rol de IAM con permisos para ejecutar la función y acceder a otros servicios de AWS (VPC, S3, Secrets Manager, etc.).
- Si se usa dentro de una VPC: subnets, security groups y, opcionalmente, NAT Gateway para salida a internet.
- Para exponer mediante HTTP: Amazon API Gateway (REST API o HTTP API) como trigger.
- Para funciones largas o con estado: considerar Step Functions o contenedores Fargate en lugar de Lambda.

## 6. Consideraciones para AllpaOrigen

Ventaja: costo cercano a cero en periodos de baja actividad, ideal para sender-service o endpoints poco usados. Riesgo: diagnostico-service procesa archivos grandes y raster; ejecutarlo en Lambda elevaría el costo por GB-segundo y podría superar el límite de 15 minutos de ejecución. El BFF del FrontEnd en Astro puede ir en funciones de Amplify o Lambda según la arquitectura híbrida elegida.

## 7. Referencia

Página oficial: https://aws.amazon.com/lambda/pricing/
Documentación: https://docs.aws.amazon.com/whitepapers/latest/how-aws-pricing-works/aws-lambda.html