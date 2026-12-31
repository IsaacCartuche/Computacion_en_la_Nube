# AWS Amplify Hosting - Ficha técnica especializada

## 1. Qué es el servicio

AWS Amplify Hosting es un servicio de alojamiento y despliegue continuo para aplicaciones web frontend y backends serverless, gestionado por AWS. Está optimizado para frameworks modernos como Astro, React, Next.js, Vue, Angular, Flutter y React Native para web. Permite conectar un repositorio de código (GitHub, GitLab, Bitbucket o AWS CodeCommit) y desplegar automáticamente en cada push, con certificados SSL públicos gestionados, dominios personalizados y entrega a través de la red de distribución de contenido integrada.

En el contexto del proyecto AllpaOrigen, Amplify Hosting es candidato para el portal web SSR en Astro (FrontEnd), para la landing de Agrobamba_Web y, opcionalmente, para el E-Commerce si se desea mantenerlo separado del núcleo EUDR. También puede ejecutar funciones serverless para el BFF (Backend for Frontend) que reside en `FrontEnd/src/pages/api/`, evitando exponer claves internas al navegador.

## 2. Mejor forma de aprovecharlo en el proyecto

- Desplegar el FrontEnd Astro SSR conectado al repositorio, con build automático en cada rama y dominio personalizado con SSL incluido.
- Usar las funciones serverless de Amplify para el BFF del FrontEnd, de modo que el navegador nunca consuma directamente las APIs internas de auth-service, exped-service, diagnostico-service ni supplier-service.
- Aprovechar el despliegue por ramas para entornos de desarrollo, preproducción y producción sin gestionar servidores.
- Integrar AWS WAF mediante los planes Pro o Pro Plus (web ACLs y reglas de firewall) si se requiere protección de nivel web.
- No usar Amplify para el binario nativo de la App_Mobile (Expo/React Native); ese se distribuye por tiendas de aplicaciones. Amplify sí puede usarse para distribuir la versión web de la app si existiera.

## 3. Costos y modos de pago (referencia)

AWS Amplify Hosting ofrece dos modelos de facturación: planes mensuales flat rate (Basic, Pro, Pro Plus) y, históricamente, pago por uso por minutos de build, almacenamiento, transferencia y solicitudes SSR. Actualmente los planes flat rate cubren el hosting y el backend gestionado; los recursos de AWS subyacentes (Route 53, CloudWatch Logs, etc.) se facturan por separado.

### Planes mensuales flat rate (por cuenta de AWS, sin cargo por asiento)

| Concepto | Basic | Pro | Pro Plus |
|---|---|---|---|
| Precio mensual | $0 / mes | $20 / mes | $45 / mes |
| Apps máximas | Hasta 25 | Hasta 50 | Hasta 100 |
| Entornos por app | Hasta 2 | Hasta 5 | Hasta 10 |
| Backends máximos | Hasta 2 | Hasta 10 | Hasta 20 |
| Ramas de backend concurrentes | Hasta 10 | Hasta 40 | Hasta 60 |
| Compute duration, incluyendo builds | 5 vCPU-horas | 100 vCPU-horas | 150 vCPU-horas |
| Compute memory, incluyendo builds | 400 GB-horas | 1,000 GB-horas | 1,500 GB-horas |
| Solicitudes CDN | 1 millón | 1 millón | 10 millones |
| Transferencia de datos | 100 GB | 1 TB | 50 TB |
| Cómputo de backend (BCU-horas) | 100 BCU-horas por backend (no compartido) | 300 BCU-horas (compartido) | 600 BCU-horas (compartido) |
| Almacenamiento de base de datos | Hasta 2 GB-mes para la cuenta, hasta 1 GB-mes por rama | 10 GB-mes | 20 GB-mes |
| Recuperación a un momento dado (PITR) | Ninguna | 7 días | 14 días |
| Web ACLs (firewall) | Ninguna | Hasta 5 | Hasta 10 |
| Reglas de firewall por web ACL | Ninguna | Hasta 10 | Hasta 20 |
| AWS WAF y AWS Shield Standard | Incluido | Incluido, 15 reglas personalizadas | Incluido, bot management |
| Overage (cobro por exceso) | No aplica; el servicio se detiene al pasar el límite | Opcional, con tope configurable | Opcional, con tope configurable |

**Comportamiento al superar el allowance:**
- **Basic:** Amplify deja de servir el sitio cuando en un ciclo de facturación se superan 1 millón de solicitudes CDN o 100 GB de transferencia. Vuelve a servir al inicio del siguiente ciclo o al upgrading.
- **Pro:** se detiene al pasar 3 millones de solicitudes o 3 TB, o si el uso se mantiene por encima del allowance durante 3 ciclos consecutivos.
- **Pro Plus:** se detiene al pasar 30 millones de solicitudes o 150 TB, o tras 3 ciclos consecutivos por encima del allowance.

**Overage:** Pro y Pro Plus pueden activar cobro por exceso de compute y backend compute, con un tope (cap) para que la factura no supere el precio del plan más el tope. La transferencia de datos y las solicitudes nunca generan cargos adicionales más allá del plan; si se superan, el servicio se detiene.

### Pago por uso histórico (build minutes y SSR)

Si se utiliza el modelo de pago por consumo (heredado o para casos específicos fuera de los planes flat rate):

| Concepto | Nivel gratuito (12 meses) | Sin nivel gratuito |
|---|---|---|
| Build y despliegue, instancia estándar (8 GB, 4 vCPU) | Hasta 1,000 minutos al mes | $0.01 por minuto |
| Build y despliegue, instancia grande (16 GB, 8 vCPU) | No aplicable | $0.025 por minuto |
| Build y despliegue, instancia extra grande (72 GB, 36 vCPU) | No aplicable | $0.10 por minuto |
| Almacenamiento en CDN | Hasta 5 GB al mes | $0.023 por GB al mes (recurrente hasta eliminar la app) |
| Transferencia de datos salida | Hasta 15 GB al mes | $0.15 por GB servido |
| Solicitudes SSR (request count) | Hasta 500,000 solicitudes al mes | $0.30 por millón de solicitudes |
| Duración de solicitud SSR | Hasta 100 GB-hora al mes | $0.20 por hora (GB-hora) |
| AWS WAF | No incluido | $15 al mes por app de Amplify + costo de WAF |

Desde julio de 2025, los clientes nuevos de AWS pueden recibir hasta $200 en créditos del AWS Free Tier aplicables a servicios elegibles, incluido Amplify.

## 4. Planes de pago

- **Plan Basic:** $0 al mes, sin límite de tiempo. Incluye hosting, base de datos PostgreSQL, autenticación y Data API. Cuando se agota un recurso, ese recurso se pausa hasta el próximo mes. Nunca genera costo.
- **Plan Pro:** $20 al mes, más overages opcionales. Indicado para producción. Incluye 100 vCPU-horas, 1 TB de transferencia, 1 millón de solicitudes CDN, 300 BCU-horas de backend y 10 GB-mes de base de datos.
- **Plan Pro Plus:** $45 al mes, más overages opcionales. Indicado para aplicaciones que generan ingresos. Incluye 150 vCPU-horas, 50 TB de transferencia, 10 millones de solicitudes CDN, 600 BCU-horas de backend y 20 GB-mes de base de datos.
- **Recursos AWS conectados:** Route 53, CloudWatch Logs y otros recursos de AWS vinculados a la app de Amplify se facturan por separado según sus propias tarifas.

## 5. Requisitos

- Repositorio de código en GitHub, GitLab, Bitbucket o AWS CodeCommit.
- Cuenta de AWS con permisos para crear recursos de Amplify, IAM, Route 53 (si se usa dominio personalizado) y AWS WAF (opcional).
- Node.js versión compatible con el framework (para Astro, Node >= 22.23.4 y npm >= 10.9.7 según la documentación del proyecto).
- Archivo de configuración de build (`amplify.yml` o configuración desde consola) que defina las etapas de build, artefactos y pruebas.
- Para SSL personalizado: dominio propiedad del usuario y acceso a la configuración DNS para validar la propiedad.
- Para el BFF: las variables de entorno sensibles (claves internas, DATABASE_URL, etc.) deben configurarse en la consola de Amplify y nunca incrustarse en el código frontend.

## 6. Consideraciones para AllpaOrigen

Ventaja: reduce la operatividad al eliminar la gestión de servidores para el frontend y el BFF. Los planes flat rate ofrecen previsibilidad de costo mensual fijo. Riesgo: si el renderizado SSR del FrontEnd es constante y de larga duración, los vCPU-horas y GB-horas de compute pueden agotarse rápidamente en el plan Basic o requerir el plan Pro/Pro Plus. Diagnostico-service y otros microservicios backend no deben ir en Amplify Hosting; corres a ECS Fargate, Lambda o EC2 según la arquitectura elegida.

## 7. Referencia

Página oficial: https://aws.amazon.com/amplify/pricing/
Documentación: https://docs.aws.amazon.com/amplify/latest/userguide/pricing.html