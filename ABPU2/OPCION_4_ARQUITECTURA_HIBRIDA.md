# Opcion 4 - Arquitectura híbrida: Amplify Hosting para frontend y BFF, ECS Fargate para backend pesado en AllpaOrigen

## 1. Topologia de despliegue

La cuarta arquitectura propuesta para el nucleo EUDR de AllpaOrigen es un modelo híbrido que combina AWS Amplify Hosting para la capa de presentación y el BFF (Backend for Frontend) con Amazon ECS sobre AWS Fargate para los servicios de backend más pesados o con requisitos de estado y conexión prolongada. En este modelo, el portal web en Astro SSR y la landing de Agrobamba_Web se despliegan en AWS Amplify Hosting, conectados a sus respectivos repositorios de código para habilitar el despliegue continuo por push, con certificados SSL públicos gestionados y entrega mediante la red de distribución de contenido integrada de Amplify. El BFF del FrontEnd, actualmente ubicado en FrontEnd/src/pages/api/, se reimplementa como funciones serverless dentro de Amplify o como funciones AWS Lambda expuestas mediante Amazon API Gateway en modo HTTP API, de modo que el navegador nunca consuma directamente las APIs internas de auth-service, exped-service, diagnostico-service ni supplier-service, y nunca reciba claves de servidor a servidor.

La capa de logica de negocio se divide en dos subcapas. Por un lado, los servicios más ligeros o con tráfico esporádico, como auth-service, sender-service y, opcionalmente, supplier-service, se implementan como funciones AWS Lambda expuestas mediante API Gateway HTTP, pagando solo por invocaciones y tiempo de ejecución. Por otro lado, los servicios más pesados o con requisitos de estado y conexión prolongada, como exped-service y diagnostico-service, se ejecutan como tareas de contenedor sobre Amazon ECS Fargate, con su propia asignación de CPU y memoria, expuestos mediante un Application Load Balancer que reparte el tráfico y termina TLS. auth-service también puede ejecutarse en Fargate si se prefiere mantener todos los servicios de backend bajo el mismo modelo de contenedores, pero en el modelo híbrido recomendado se evalúa llevarlo a Lambda por su patrón de autenticación y validación de sesiones, que es esporádico y de corta duración.

La capa de persistencia relacional se aloja en Amazon RDS para PostgreSQL o Amazon Aurora Serverless v2, con bases lógicas separadas por servicio (auth, exped, diagnostico y supplier) y credenciales individuales. Para diagnostico-service se habilita PostGIS para soportar geometrías y productos espaciales. El almacenamiento de objetos, documentos privados, productos aéreos, GeoTIFF, COG, informes y datos públicos de lotes se migra a Amazon S3, eliminando el riesgo de disco efímero. Las credenciales y claves sensibles se protegen en AWS Secrets Manager y la configuración no sensible reside en AWS Systems Manager Parameter Store. La observabilidad se centraliza en Amazon CloudWatch, el correo transaccional se envía mediante Amazon SES en sustitución de Resend, y el anchor-worker se ejecuta como una tarea de Fargate programada o un proceso externo aislado. E-Commerce, Agrobamba y Engram se mantienen como proyectos independientes y no se incluyen en este cálculo del núcleo EUDR.

## 2. Decisiones de diseno: servicios, modelos de compra y justificacion de costo

En la arquitectura híbrida la decisión de diseño es dual: por un lado, se elige AWS Amplify Hosting para el frontend y el BFF, y por otro, se elige Amazon ECS Fargate para el backend pesado y AWS Lambda para los servicios ligeros. Para Amplify Hosting se selecciona el plan Basic, con costo mensual cero, que incluye hasta cinco aplicaciones, dos entornos por aplicación, dos backends, cinco vCPU-horas de compute incluyendo builds, 400 GB-horas de memoria, un millón de solicitudes CDN, 100 GB de transferencia de datos y 100 BCU-horas de compute de backend. Este plan es suficiente para la etapa inicial con veinte builds mensuales estimados, doscientas mil solicitudes SSR mensuales y cincuenta gigabytes de transferencia, sin generar cargos mientras no se supere dicho allowance. Si el tráfico del frontend crece más allá del allowance, se evaluaría migrar al plan Pro a veinte dólares al mes.

Para el BFF y los servicios ligeros (auth-service y sender-service) se usa AWS Lambda bajo demanda, sin concurrencia provista. El nivel gratuito de Lambda incluye un millón de solicitudes y cuatrocientos mil GB-segundos de cómputo al mes, de forma permanente. Con dos millones de solicitudes mensuales totales en el núcleo, y asignando aproximadamente quinientos mil a auth-service y cincuenta mil a sender-service, la mayor parte de las invocaciones queda dentro del allowance gratuito o tiene un costo marginal de cero con veinte centavos por millón de solicitudes adicionales. La duración se dimensiona con funciones de quinientos veinticuatro megabytes de memoria y un tiempo promedio de trescientos milésimas de segundo por solicitud, manteniéndose dentro del allowance de GB-segundos gratuitos. No se habilita concurrencia provista porque las cargas son esporádicas y el proyecto se encuentra en etapa inicial.

Para el backend pesado (exped-service y diagnostico-service, y opcionalmente supplier-service) se usa Amazon ECS Fargate con modelo de compra On-Demand. exped-service recibe un vCPU y dos gigabytes de memoria, diagnostico-service recibe dos vCPUs y ocho gigabytes de memoria, y supplier-service recibe cero coma cinco vCPU y un gigabyte de memoria. Todas las tareas se ejecutan las setecientas treinta horas del mes. Se descarta Fargate Spot para las tareas siempre encendidas del núcleo porque las instancias pueden ser interrumpidas con dos minutos de aviso, lo cual no es aceptable para servicios de trazabilidad y diagnóstico que requieren continuidad operativa. Se descarta Compute Savings Plans en esta fase inicial porque exige un compromiso de gasto por hora durante uno o tres años, y el proyecto aún no tiene un patrón de uso estable que justifique ese compromiso.

El Application Load Balancer se despliega en dos zonas de disponibilidad solo para los servicios en Fargate (exped-service, diagnostico-service y, si corresponde, supplier-service), con un costo fijo de cero punto cero veintidos cinco dólares por hora (aproximadamente dieciocho con cuarenta y tres centavos mensuales) más cero punto cero cinco dólares por hora por cada dirección IPv4 pública (aproximadamente siete con treinta centavos mensuales para dos zonas). Los servicios en Lambda no requieren ALB porque se exponen mediante API Gateway. Esta división permite evitar el costo fijo del ALB para servicios que no lo necesitan, concentrando la inversión en balanceo solo donde es indispensable por la naturaleza de conexión prolongada de los contenedores.

La estrategia de bases de datos se basa en Amazon RDS para PostgreSQL con instancias Single-AZ durante la etapa inicial, con la intención de migrar a Multi-AZ en producción. Se propone db.t4g.small para auth y supplier, y db.t4g.medium para exped y diagnostico, con almacenamiento gp3. Alternativamente, se podría evaluar Aurora Serverless v2 para las bases con tráfico variable, pero en este modelo híbrido se mantiene RDS por su compatibilidad directa con contenedores Fargate y su comportamiento predecible para servicios siempre encendidos.

## 3. Estrategia de almacenamiento y persistencia adoptada

La estrategia de almacenamiento se basa en la separación estricta entre datos relacionales, objetos y secretos, eliminando el riesgo de disco efímero identificado en la documentación del proyecto al usar Render o Docker Compose local. Las bases de datos relacionales auth, exped, diagnostico y supplier se implementan como bases lógicas separadas dentro de Amazon RDS para PostgreSQL, cada una con su propio usuario y credenciales, evitando compartir una única instancia o credencial para todos los servicios. Para diagnostico-service se habilita PostGIS para soportar geometrías, productos GeoTIFF y COG, y monitoreo aéreo, manteniendo los metadatos espaciales en la base relacional y los archivos binarios más pesados en S3.

El almacenamiento de objetos se centraliza en Amazon S3 con buckets privados para documentos de expedientes, informes y productos aéreos internos, y buckets públicos con distribución mediante CloudFront o el CDN integrado de Amplify para datos públicos de trazabilidad de lotes. Se configuran políticas de ciclo de vida para mover objetos de acceso infrecuente a clases más económicas (S3 Standard-IA o Intelligent-Tiering) y para archivar en Glacier Flexible Retrieval o Deep Archive los backups y registros de auditoría que no requieran recuperación inmediata. El versionado y el bloqueo de acceso público por defecto se activan para prevenir exposición accidental de datos sensibles.

Las credenciales y secretos se almacenan en AWS Secrets Manager, nunca en variables de entorno del frontend, en el código fuente ni en repositorios. Las funciones Lambda y las tareas de Fargate recuperan sus secretos mediante el SDK de AWS con el AWS Parameters and Secrets Lambda extension o cacheando el valor en el entorno de ejecución para reducir llamadas a GetSecretValue y evitar encarecer la factura. La configuración no sensible se aloja en Systems Manager Parameter Store en el nivel estándar, que es gratuito para hasta diez mil parámetros y valores de hasta cuatro kilobytes.

La estrategia de respaldo incluye copias de seguridad automáticas de RDS con retención de hasta treinta y cinco días, almacenamiento de backup gratuito hasta el cien por ciento del almacenamiento provisionado de la base de datos, y snapshots manuales para puntos de restauración específicos. Se programa una prueba de restauración trimestral en un entorno de preproducción para validar la integridad de los datos antes de considerar el despliegue productivo.

## 4. Estado del empaquetamiento en contenedores y plan de despliegue

El proyecto AllpaOrigen ya cuenta con manifiestos Docker y Docker Compose para sus microservicios FastAPI, lo que significa que el backend está parcialmente empaquetado en contenedores en su entorno local. Esta condición facilita la migración de los servicios que irán a Fargate (exped-service, diagnostico-service y supplier-service), porque las imágenes existentes pueden reutilizarse con ajustes mínimos para ejecutarse en el entorno gestionado de AWS. Cada microservicio destinado a Fargate se empaqueta en su propia imagen de Docker y se almacena en Amazon ECR, con un registro de imagen por servicio y etiquetas de versión. Los servicios destinados a Lambda (auth-service y sender-service) se empaquetan como funciones Lambda, ya sea como archivos ZIP con dependencias de Python o como imágenes de contenedor de hasta diez gigabytes almacenadas en ECR, reutilizando los Dockerfiles existentes para mantener las dependencias de Prisma, Psycopg, Shapely, NumPy, PyProj, Rasterio, GDAL, HTTPX, Web3 y FastAPI.

El plan de despliegue se estructura en fases. La fase uno consiste en revisar y optimizar los Dockerfiles existentes para los servicios que irán a Fargate, subir las imágenes a Amazon ECR, y reempaquetar auth-service y sender-service como funciones Lambda. La fase dos implica crear el clúster de ECS con proveedor de capacidad Fargate, definir las definiciones de tarea para exped-service, diagnostico-service y supplier-service, crear los servicios de ECS y configurar el Application Load Balancer con target groups solo para estos servicios. La fase tres implica crear las funciones Lambda para auth-service y sender-service, exponerlas mediante API Gateway HTTP con etapas (dev, preprod, prod), y configurar throttling y quotas por etapa. La fase cuatro despliega las bases de datos en Amazon RDS, ejecuta las migraciones de Prisma en un entorno controlado mediante el script db_push_protegido.py sin usar --accept-data-loss, y configura los usuarios con privilegios mínimos por servicio. La fase cinco despliega el FrontEnd en Astro en Amplify Hosting conectado al repositorio, con build automático por rama y variables de entorno configuradas en consola para evitar exponer claves internas al navegador. El BFF del FrontEnd se reimplementa como funciones serverless de Amplify o Lambda que actúan como capa de seguridad entre el navegador y las APIs internas. La fase seis configura el anchor-worker como una tarea de Fargate programada mediante EventBridge o un proceso externo aislado, establece las reglas de enrutamiento y seguridad, y habilita CloudWatch para logs, métricas y alarmas. La fase siete valida flujos completos con datos sintéticos, prueba la restauración de backups y ajusta los recursos de vCPU, memoria y memoria de Lambda según el comportamiento real antes de promover el entorno a producción en Polygon Amoy.

El despliegue de frontend y backend puede orquestarse mediante AWS CodePipeline o GitHub Actions, integrando pruebas unitarias y de integración antes de promover cambios a producción. Como el proyecto carece de .git en el entorno revisado, se recomienda inicializar un repositorio remoto y configurar ramas de protección antes de automatizar el despliegue continuo. La aplicación móvil en Expo no se despliega en Fargate ni en Amplify como binario nativo; se distribuye mediante las tiendas de aplicaciones, aunque su backend consume las APIs expuestas por el balanceador de carga o API Gateway.

## 5. Riesgos identificados y medidas de mitigacion

El principal riesgo de la arquitectura híbrida es la complejidad operativa de gestionar dos modelos de cómputo diferentes (Fargate y Lambda) junto con Amplify Hosting, lo cual aumenta la superficie de configuración y la curva de aprendizaje del equipo. Se mitiga definiendo convenciones claras de nombres, usando infraestructura como código (CloudFormation, AWS SAM o Terraform) para reproducir entornos, y documentando las responsabilidades de cada capa. Otro riesgo es el costo de diagnostico-service si se ejecuta en Fargate con procesamiento de archivos GeoTIFF y COG grandes, ya que el costo por hora de vCPU y memoria puede ser elevado para tareas intensivas y prolongadas. Se mitiga asignando suficientes recursos a la tarea de Fargate, utilizando S3 para almacenar archivos intermedios y finales, y considerando la ejecución de trabajos de procesamiento pesado como tareas Fargate Spot o bajo demanda si toleran interrupciones.

El costo fijo del Application Load Balancer, de aproximadamente veintitrés con setenta y tres centavos mensuales incluso sin tráfico, solo se justifica para los servicios en Fargate. Si exped-service o diagnostico-service tienen tráfico muy bajo, el ALB podría representar una parte desproporcionada del costo. Se mitiga evaluando si estos servicios pueden exponerse mediante API Gateway o directamente con service discovery de ECS en etapas de desarrollo, reservando el ALB para preproducción y producción.

La dependencia de múltiples servicios de AWS (Amplify, API Gateway, Lambda, Fargate, RDS, ALB, S3, Secrets Manager, CloudWatch, SES) aumenta la superficie de facturación y la dificultad de atribuir costos a cada microservicio. Se mitiga usando AWS Cost Explorer con etiquetas de asignación de costos por servicio y por entorno, y revisando la factura mensualmente para detectar anomalías.

La seguridad del anchor-worker y la clave privada del relayer de Polygon representa un riesgo financiero y operativo, pues paga gas en transacciones blockchain. La mitigación consiste en almacenar la clave exclusivamente en Secrets Manager, nunca incluirla en el frontend ni en variables expuestas al navegador, ejecutar el worker en un entorno aislado con roles de IAM mínimos, y establecer límites de gas y alertas de monitoreo para detectar transacciones inesperadas.

El cumplimiento de la normativa EUDR y la trazabilidad blockchain requieren que los contratos en Polygon Amoy se desplieguen y verifiquen oficialmente antes de producción, con validación de vectores cruzados entre Python, TypeScript y Solidity. Se mitiga programando auditorías de los contratos HuellaTrazabilidad, HuellaTrazabilidadV2 y RegistroValidacionFinca, y definiendo una estrategia de migración de tablas M3 heredadas con el script db_push_protegido.py sin usar --accept-data-loss.

Finalmente, la falta de pruebas automatizadas completas, el error histórico de astro check en el FrontEnd y la ausencia de un build real de la aplicación móvil son riesgos de calidad que se mitigan ejecutando pruebas de carga, restauraciones de backup y validaciones de CORS por ambiente antes de pasar al entorno productivo, y priorizando la corrección de los errores de Astro y la configuración del despliegue móvil en fases posteriores al despliegue del núcleo backend.

## 6. Valoracion de costos estimada (mensual y anual)

Con base en los supuestos definidos para el núcleo EUDR (cinco mil usuarios activos mensuales, dos millones de peticiones API, ciento sesenta y cinco gigabytes de bases de datos, quinientos gigabytes de almacenamiento en S3, cinco mil correos transaccionales mensuales y veinte builds mensuales en Amplify), se presenta a continuación el costo mensual estimado en la región us-east-1, en dólares estadounidenses, con precios referenciales sujetos a confirmación en la calculadora de AWS.

### Frontend y BFF con AWS Amplify Hosting

| Componente | Servicio | Concepto estimado | Costo mensual |
|---|---|---|---|
| Frontend Astro SSR | Amplify Hosting Basic | Builds, SSR, CDN, transferencia dentro del allowance | $0.00 |
| BFF del FrontEnd | Amplify functions o Lambda | 20,000 solicitudes mensuales, dentro del free tier | $0.00 |
| **Subtotal frontend y BFF** | | | **$0.00** |

### API Gateway y AWS Lambda para servicios ligeros

| Componente | Servicio | Concepto estimado | Costo mensual |
|---|---|---|---|
| API Gateway HTTP | 2 millones de solicitudes totales, parte en Lambda | $1.00 por millón adicional | $2.00 |
| AWS Lambda | auth-service y sender-service, dentro del free tier mayormente | $0.20 por millón adicional | $0.20 |
| **Subtotal API y Lambda** | | | **$2.20** |

### Cómputo de contenedores con AWS Fargate para backend pesado

| Servicio | vCPU | Memoria (GB) | Costo mensual estimado |
|---|---|---|---|
| exped-service | 1 | 2 | $36.04 |
| diagnostico-service | 2 | 8 | $85.06 |
| supplier-service | 0.5 | 1 | $18.02 |
| **Subtotal Fargate** | | | **$139.12** |

### Servicios de red y balanceo (solo para servicios Fargate)

| Componente | Concepto | Costo mensual estimado |
|---|---|---|
| Application Load Balancer | 730 horas en 2 zonas de disponibilidad | $16.43 |
| Direcciones IPv4 públicas | 2 direcciones x $0.005 x 730 horas | $7.30 |
| LCU (tráfico bajo inicial) | Estimado bajo consumo | $1.00 |
| **Subtotal ALB** | | **$24.73** |

### Bases de datos con Amazon RDS para PostgreSQL (Single-AZ, etapa inicial)

| Base de datos | Clase de instancia | Almacenamiento gp3 | Costo mensual estimado |
|---|---|---|---|
| auth | db.t4g.small | 5 GB | $23.36 + $0.58 = $23.94 |
| exped | db.t4g.medium | 50 GB | $47.45 + $5.75 = $53.20 |
| diagnostico | db.t4g.medium | 100 GB | $47.45 + $11.50 = $58.95 |
| supplier | db.t4g.small | 10 GB | $23.36 + $1.15 = $24.51 |
| **Subtotal RDS** | | | **$160.60** |

### Almacenamiento de objetos, secretos, observabilidad y correo

| Componente | Servicio | Concepto estimado | Costo mensual |
|---|---|---|---|
| Almacenamiento objetos | Amazon S3 | 500 GB Standard, PUT/GET, transferencia salida | $34.50 |
| Secretos | Secrets Manager | 20 secretos y 2,000 llamadas API | $8.01 |
| Observabilidad | CloudWatch | 50 GB logs, 200 métricas, 20 alarmas | $87.00 |
| Correo transaccional | Amazon SES | 5,000 emails plan à la carte | $0.50 |
| **Subtotal servicios transversales** | | | **$130.01** |

| Total mensual estimado | | **$456.06** |
| Total anual estimado | | **$5,472.72** |

El costo mensual de aproximadamente cuatrocientos cincuenta y seis dólares con seis centavos y el costo anual de unos cinco mil cuatrocientos setenta y dos dólares con setenta y dos centavos sitúan a esta arquitectura como una alternativa intermedia entre la arquitectura totalmente serverless y la arquitectura basada únicamente en ECS Fargate. Es ligeramente más barata que la opción Fargate completo porque auth-service y sender-service se ejecutan en Lambda bajo demanda, evitando el costo fijo de instancias de contenedor para servicios esporádicos. Sin embargo, sigue siendo más cara que la arquitectura totalmente serverless en la etapa inicial debido al costo fijo de Fargate para exped-service y diagnostico-service y del Application Load Balancer. La ventaja principal es que combina la simplicidad operativa de Amplify para el frontend y el BFF con la robustez y el rendimiento estable de contenedores gestionados para los servicios críticos de estado y conexión prolongada.

## 7. Rendimiento, seguridad, capacidades y formas de despliegue

Desde el punto de vista del rendimiento, la arquitectura híbrida permite usar el modelo de cómputo más adecuado para cada tipo de carga. Las funciones Lambda para auth-service y sender-service escalan automáticamente en función del número de solicitudes concurrentes, sin necesidad de aprovisionar capacidad previa, lo cual es adecuado para patrones de tráfico variables y esporádicos. Las tareas de Fargate para exped-service y diagnostico-service ofrecen un rendimiento más estable y predecible para servicios con conexión prolongada, procesamiento de archivos grandes y estado entre peticiones, sin los límites de tiempo de ejecución de Lambda. El Application Load Balancer distribuye el tráfico entre las tareas de Fargate saludables y termina TLS, mientras que API Gateway HTTP expone las funciones Lambda con baja latencia. Amplify Hosting entrega el frontend mediante su red de distribución de contenido integrada, reduciendo la latencia para usuarios finales.

En materia de seguridad, la arquitectura se basa en el modelo de responsabilidad compartida de AWS. AWS gestiona la seguridad de la infraestructura subyacente de Amplify, Lambda y Fargate, mientras que el cliente es responsable de configurar correctamente los roles de IAM, los security groups de los contenedores y las bases de datos, los secretos en Secrets Manager y las políticas de acceso a S3. El uso de AWS Certificate Manager para certificados SSL públicos, la integración opcional con AWS WAF en Amplify o API Gateway, y el control de acceso basado en roles por microservicio reducen la superficie de ataque. La separación de bases de datos lógicas por servicio y el uso de credenciales individuales cumplen con el principio de privilegio mínimo. El BFF actúa como capa de seguridad intermedia, evitando que el navegador exponga claves internas ni llame directamente a APIs de servidor a servidor.

Las capacidades de la plataforma incluyen escalado automático de funciones Lambda y tareas de Fargate, alta disponibilidad regional de los servicios administrados, copias de seguridad automáticas de RDS, versionado de objetos en S3 y monitoreo centralizado en CloudWatch. Las formas de despliegue son nativas de la nube: despliegue continuo conectado a repositorio para Amplify, implementación de funciones Lambda mediante consola, CLI de AWS, CloudFormation, AWS SAM o CodePipeline, y implementación de contenedores mediante Amazon ECS y ECR. El frontend y el BFF se despliegan continuamente desde el repositorio en Amplify Hosting.

La migración desde la plataforma actual (Docker Compose local y manifiestos fragmentados de Render) requiere reempaquetar los microservicios FastAPI destinados a Fargate como imágenes de contenedor en ECR, reempaquetar auth-service y sender-service como funciones Lambda, reconfigurar las variables de entorno en Secrets Manager y Parameter Store, y rediseñar el BFF del FrontEnd para que actúe como capa de seguridad entre el navegador y las APIs internas. Aunque existe un esfuerzo inicial de reingeniería, la migración es viable porque los servicios ya están desacoplados y contenedorizados, y no requiere cambiar el lenguaje de programación ni la arquitectura de microservicios.

## 8. Mantenibilidad, operación y migración

La mantenibilidad de la arquitectura híbrida es moderada. Por un lado, elimina la administración de servidores y clústeres EC2 para el frontend y los servicios ligeros, reduciendo la carga operativa comparado con la arquitectura EC2. Por otro lado, introduce la complejidad de gestionar dos modelos de cómputo (Fargate y Lambda) junto con Amplify Hosting, lo cual requiere conocer las particularidades de cada uno: definiciones de tarea y target groups en Fargate, configuración de funciones y eventos en Lambda, y builds y entornos en Amplify. Para mitigar esta complejidad se recomienda usar AWS CloudWatch Logs para consultar errores en contenedores y funciones, AWS X-Ray para rastrear solicitudes entre microservicios, y definir convenciones claras de nombres de funciones, tareas, etapas de API y secretos.

La operatividad diaria se reduce a monitorear el consumo de invocaciones y errores de Lambda, revisar el uso de CPU y memoria de las tareas de Fargate, supervisar las métricas del Application Load Balancer, revisar los costos de ingestión de logs en CloudWatch y garantizar que los backups automáticos de RDS se ejecuten correctamente. Dado que el proyecto carece actualmente de pruebas completas demostradas, se recomienda implementar un pipeline de pruebas automatizadas antes de promover cualquier cambio a producción, y establecer una ventana de mantenimiento mensual para revisar límites de concurrency, políticas de ciclo de vida de imágenes en ECR, políticas de ciclo de vida de objetos en S3 y rotación de secretos.

## 9. Valoración de costos con supuestos de baja carga (escenario piloto)

Este escenario asume una operación piloto temprana del núcleo EUDR con entre quinientos y mil usuarios activos mensuales, entre doscientos mil y quinientos mil peticiones API mensuales, aproximadamente dieciocho gigabytes totales en las bases de datos, entre cincuenta y cien gigabytes en Amazon S3, quinientos correos transaccionales mensuales y cinco builds mensuales en Amplify.

| Componente | Servicio | Concepto estimado (baja carga) | Costo mensual estimado |
|---|---|---|---|
| Frontend y BFF | Amplify Hosting Basic + Lambda | 5 builds, 20,000 solicitudes SSR, dentro del allowance | $0.00 |
| API y servicios ligeros | API Gateway HTTP + AWS Lambda | 350,000 solicitudes, dentro del nivel gratuito | $0.00 |
| Cómputo backend pesado | AWS Fargate | exped-service, diagnostico-service, supplier-service | $139.12 |
| Red y balanceo | Application Load Balancer | 2 zonas, solo para servicios Fargate | $24.73 |
| Bases de datos | Amazon RDS PostgreSQL | 4 bases Single-AZ, 22 GB storage total | $144.15 |
| Almacenamiento objetos | Amazon S3 | 75 GB Standard, PUT/GET, transferencia salida | $3.00 |
| Secretos | Secrets Manager | 20 secretos y llamadas mínimas | $8.02 |
| Observabilidad | CloudWatch | 10 GB logs, métricas y alarmas reducidas | $5.50 |
| Correo transaccional | Amazon SES | 500 emails plan à la carte | $0.05 |
| **Total mensual estimado** | | | **$324.57** |
| **Total anual estimado** | | | **$3,894.84** |

En este escenario de baja carga, la arquitectura híbrida se beneficia de ejecutar auth-service y sender-service en Lambda dentro del nivel gratuito, evitando el costo fijo de tareas de contenedor para servicios esporádicos. Sin embargo, sigue manteniendo el costo fijo de Fargate para exped-service y diagnostico-service, más el Application Load Balancer y las bases de datos RDS. El costo mensual estimado pasa de aproximadamente 456.06 dólares a unos 325 dólares mensuales, quedando por encima de la opción serverless pero por debajo de Fargate completo.

Conclusión. La arquitectura híbrida basada en AWS Amplify Hosting para el frontend y el BFF, AWS Lambda para servicios ligeros (auth-service y sender-service), Amazon ECS Fargate para el backend pesado (exped-service, diagnostico-service y supplier-service), Amazon RDS para bases de datos, Amazon S3 para almacenamiento de objetos, Secrets Manager para credenciales, CloudWatch para observabilidad y SES para correo transaccional constituye una alternativa equilibrada para el despliegue del núcleo EUDR de AllpaOrigen en AWS. Ofrece costos mensuales moderados, ligeramente inferiores a la opción Fargate completo pero superiores a la opción serverless en la etapa inicial, y combina la simplicidad operativa de Amplify y Lambda con la robustez y el rendimiento estable de contenedores gestionados para servicios críticos. Su principal ventaja es la flexibilidad para asignar el modelo de cómputo más adecuado a cada microservicio según su naturaleza de tráfico, conexión y estado, aunque su complejidad operativa es mayor que la de una arquitectura homogénea.