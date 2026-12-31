# Elastic Load Balancing - Application Load Balancer (ALB) - Ficha técnica especializada

## 1. Qué es el servicio

Elastic Load Balancing (ELB) distribuye el tráfico de entrada entre múltiples destinos, como instancias EC2, contenedores ECS, funciones Lambda o direcciones IP. El Application Load Balancer (ALB) opera en el nivel de aplicación (capa 7) y es ideal para tráfico HTTP y HTTPS. Soporta enrutamiento basado en rutas y host, terminación TLS, WebSockets e integración con AWS WAF.

En el proyecto AllpaOrigen, ALB es candidato para exponer los microservicios backend (auth-service, exped-service, diagnostico-service, supplier-service) si se despliegan en ECS Fargate o EC2, distribuyendo el tráfico y terminando SSL antes de llegar a los contenedores o instancias.

## 2. Mejor forma de aprovecharlo en el proyecto

- Colocar un ALB frente a los servicios backend para distribuir solicitudes entre múltiples tareas de Fargate o instancias EC2 en distintas zonas de disponibilidad.
- Usar el ALB para terminar TLS (certificado de AWS Certificate Manager, gratuito) y descargar la carga de cifrado de los microservicios.
- Configurar target groups por servicio (auth-service, exped-service, etc.) con health checks para detectar instancias no saludables.
- Usar reglas de enrutamiento para dirigir tráfico por path (por ejemplo, /api/auth/* a auth-service, /api/v1/fincas/* a exped-service).
- Habilitar AWS WAF en el ALB si se requiere protección contra inyección SQL, cross-site scripting y bots (costo adicional).
- Para tráfico interno entre servicios (S2S), considerar un Network Load Balancer (NLB) o AWS PrivateLink en lugar de ALB si se requiere menor latencia y costo.
- No usar ALB si el frontend se despliega exclusivamente en Amplify Hosting y no hay contenedores ni instancias backend que expongan; en ese caso, el ALB solo sería necesario si se exponen microservicios directamente a internet.

## 3. Costos y modos de pago (us-east-1, referencia)

ALB se cobra por hora o fracción de hora que el balanceador está ejecutándose, y por Unidades de Capacidad de Balanceador de Carga (LCU) usadas por minuto. Cada hora parcial se factura como hora completa.

| Concepto | Precio (us-east-1) |
|---|---|
| Balanceador por hora | $0.0225 por hora (aprox. $16.43 al mes) |
| LCU por hora | $0.008 por LCU-hora |
| Reserva de LCU (opcional) | $0.008 por LCU-hora reservada |
| Dirección IPv4 pública por zona de disponibilidad | $0.005 por hora cada una |

Una LCU se mide por el mayor de estos cuatro dimensiones: 25 nuevas conexiones por segundo, 3,000 conexiones activas por minuto, 1 GB procesado por hora (0.4 GB para destinos Lambda), o 1,000 evaluaciones de regla por segundo (las primeras 10 reglas son gratuitas). Solo se cobra la dimensión de mayor uso.

Ejemplo: un ALB en dos zonas sin tráfico cuesta aproximadamente $23.73 al mes ($16.43 por horas + $7.30 por dos direcciones IPv4 públicas). Con tráfico moderado, el costo de LCU suele ser bajo frente al costo fijo del balanceador.

## 4. Planes de pago

- **Pago por uso (On-Demand):** se paga por hora de funcionamiento del ALB y por LCUs consumidos, sin compromisos.
- **Reserva de LCU:** permite reservar capacidad de LCU por hora para cargas predecibles, con el mismo precio por LCU que bajo demanda pero con capacidad asegurada.

## 5. Requisitos

- VPC con al menos dos subnets en distintas zonas de disponibilidad para alta disponibilidad.
- Security groups que permitan tráfico entrante en el puerto del balanceador (80/443) y saliente hacia los targets.
- Target groups con los destinos (instancias EC2, tareas ECS, direcciones IP o funciones Lambda).
- Certificado de AWS Certificate Manager (ACM) para HTTPS (gratuito).
- Opcionalmente: integración con AWS WAF para reglas de seguridad web.

## 6. Consideraciones para AllpaOrigen

Ventaja: alta disponibilidad, terminación TLS centralizada y enrutamiento inteligente para los microservicios backend. Desventaja: tiene un costo fijo mínimo de alrededor de $16.43 al mes por balanceador más direcciones IP, incluso sin tráfico, lo que puede ser relevante para un entorno de pruebas o desarrollo con presupuesto limitado. Si se usa Amplify Hosting para el frontend y los microservicios van detrás de API Gateway o directamente en Fargate con service discovery, el ALB puede ser opcional o usarse solo en la capa de entrada pública.

## 7. Referencia

Página oficial: https://aws.amazon.com/elasticloadbalancing/pricing/
Documentación: https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html