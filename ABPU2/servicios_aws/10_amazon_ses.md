# Amazon SES - Ficha técnica especializada

## 1. Qué es el servicio

Amazon Simple Email Service (SES) es un servicio de envío de correo electrónico transaccional y de marketing escalable y económico. Permite enviar correos electrónicos salientes (outbound) y recibir correos entrantes (inbound), con soporte para adjuntos, plantillas, dominios verificados y IP dedicadas. En el proyecto AllpaOrigen, SES es el candidato para reemplazar a Resend en el entorno de AWS, específicamente para el servicio sender-service que gestiona correos de bienvenida, verificación, recuperación de contraseña y notificaciones.

## 2. Mejor forma de aprovecharlo en el proyecto

- Configurar sender-service para usar Amazon SES mediante su API SMTP o la API de AWS SDK en lugar de Resend.
- Verificar el dominio de correo (por ejemplo, @allpaorigen.example) en SES antes de enviar en producción.
- Usar el plan à la carte (pago por uso) si el volumen de correo es bajo o moderado, ya que no tiene cuota mensual fija y cuesta $0.10 por cada 1,000 correos.
- Usar el plan Essentials ($0.16 por cada 1,000 correos) si se prefiere el plan por defecto de cuentas nuevas y no se requiere características de Pro o Enterprise.
- Configurar SPF, DKIM y DMARC para mejorar la entregabilidad y evitar que los correos sean marcados como spam.
- Monitorear métricas de rebote, quejas y entregas mediante CloudWatch y el dashboard de SES.
- Nunca incluir claves de API de SES en el frontend ni en la app móvil; sender-service las consume internamente con autenticación X-Internal-Api-Key.

## 3. Costos y modos de pago (referencia, us-east-1)

Amazon SES ofrece varios planes de envío de correo saliente (outbound email):

| Plan | Por cada 1,000 correos (primeros 10 millones) | Cuota mensual fija por cuenta y región |
|---|---|---|
| À la carte | $0.10 | Ninguna |
| Essentials | $0.16 | Ninguna |
| Pro | $0.22 | $105 |
| Enterprise | $0.23 | $500 |

Desde 10 a 100 millones de correos al mes, los precios bajan (por ejemplo, Essentials: $0.14 por 1,000). Por encima de 100 millones, bajan aún más (Essentials: $0.11 por 1,000).

### Dedicated IPs (direcciones IP dedicadas)

| Tipo | Precio | Descripción |
|---|---|---|
| Dedicated IP Standard | $24.95 por mes por IP | IP dedicada que el usuario calienta y gestiona |
| Dedicated IP Managed | $15 por mes por cuenta + tarifa por correo | AWS gestiona, escala y calienta las IP |

**Dedicated IP Managed - tarifa por correo:**
- 0 a 10 millones: $0.08 por 1,000 correos
- 10 a 50 millones: $0.04 por 1,000 correos
- 50 a 100 millones: $0.02 por 1,000 correos
- Más de 100 millones: consultar

### Otros costos

| Concepto | Precio |
|---|---|
| Adjuntos | $0.12 por GB de datos en los adjuntos enviados |
| Correo entrante (inbound) | $0.10 por cada 1,000 correos |
| Fragmentos de correo entrante (256 KB cada uno) | $0.09 por cada 1,000 fragmentos |
| Virtual Deliverability Manager | $0.07 por 1,000 correos (primeros 10 millones) |
| Bring Your Own IP (BYOIP) | $24.95 por mes por IP (mínimo 256 direcciones) |

Datos adicionales:
- Las cuentas nuevas de AWS pueden recibir hasta $200 en créditos de AWS Free Tier aplicables a SES y otros servicios.
- El antiguo nivel gratuito de 3,000 mensajes ya no aparece en la página oficial; los nuevos clientes usan los créditos mencionados.
- SES empieza en modo sandbox con límites de envío; es necesario solicitar aumento de límites para producción.

Ejemplo: 100,000 correos al mes. À la carte: $10.00. Essentials: $16.00 (antes de adjuntos).

## 4. Planes de pago

- **À la carte:** pago por correo enviado, sin cuota mensual fija. Recomendado para volúmenes bajos o variables.
- **Essentials:** plan por defecto para cuentas nuevas, pago por correo a $0.16 por 1,000 en el primer tramo.
- **Pro y Enterprise:** planes con cuota mensual fija ($105 y $500 respectivamente) y tarifas ligeramente menores por correo, dirigidos a volúmenes altos que requieren soporte dedicado y características adicionales.

## 5. Requisitos

- Cuenta de AWS con acceso al servicio SES.
- Verificación de identidad de correo (dirección de correo o dominio completo) antes de enviar en producción.
- Salida del entorno de la zona de pruebas (sandbox) de SES si se requiere enviar a destinatarios no verificados o volúmenes mayores.
- Configuración de SPF, DKIM y DMARC en el DNS del dominio.
- Credenciales SMTP o claves de API de AWS para que sender-service se autentique al enviar.
- Almacenamiento de credenciales de SES en Secrets Manager o Parameter Store, no en el código.

## 6. Consideraciones para AllpaOrigen

Ventaja: SES es nativo de AWS, se integra con IAM y CloudWatch, y es más económico que Resend para volúmenes bajos (à la carte a $0.10 vs Resend con precios diferentes). Riesgo: SES empieza en modo sandbox con límites de envío; es necesario solicitar aumento de límites para producción. Para el proyecto, el plan à la carte o Essentials son suficientes para el volumen de correos transaccionales de auth-service y sender-service.

## 7. Referencia

Página oficial: https://aws.amazon.com/ses/pricing/
Documentación: https://docs.aws.amazon.com/ses/latest/dg/