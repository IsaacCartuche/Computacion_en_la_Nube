# Amazon Aurora Serverless v2 - Ficha técnica especializada

## 1. Qué es el servicio

Amazon Aurora Serverless v2 es una opción de cómputo automáticamente escalable para Amazon Aurora, compatible con PostgreSQL y MySQL. Escala el cómputo en función de la carga, medido en Aurora Capacity Units (ACU), donde una ACU equivale aproximadamente a 2 GiB de memoria con CPU y red asociadas. Se factura por segundo y puede escalar a cero ACUs (auto-pausa) en versiones recientes, eliminando el costo de cómputo cuando la base de datos está inactiva.

En el proyecto AllpaOrigen, Aurora Serverless v2 es una alternativa a RDS para PostgreSQL para las bases de datos del núcleo EUDR, especialmente si se busca que el costo de cómputo se ajuste automáticamente a la demanda y se quiera evitar pagar por una instancia siempre encendida en periodos de baja actividad.

## 2. Mejor forma de aprovecharlo en el proyecto

- Usar Aurora Serverless v2 con PostgreSQL para las bases auth, exped, diagnostico y supplier si el tráfico es variable o impredecible.
- Configurar capacidad mínima de 0 ACU para permitir auto-pausa y cero costo de cómputo en inactividad (requiere Aurora PostgreSQL 16.3, 15.7, 14.12 o 13.15 o superior).
- Configurar una capacidad máxima acorde al pico esperado para evitar que consultas pesadas saturen el clúster; se recomienda iniciar alrededor del doble del pico observado.
- Habilitar PostGIS en la instancia de diagnostico si se requiere soporte geoespacial (verificar disponibilidad en la versión de Aurora elegida).
- Usar almacenamiento Aurora separado del cómputo; el almacenamiento se factura igual que Aurora provisionado.
- Para lecturas intensivas, agregar lectores (readers) dentro del mismo clúster Serverless v2; cada lector consume ACU y se factura por separado.
- Considerar que el costo por ACU es mayor que una instancia provisionada equivalente si la base de datos está activa la mayor parte del tiempo; Aurora Serverless v2 solo ahorra dinero si la carga media baja es inferior a aproximadamente un 25-30 % del pico.

## 3. Costos y modos de pago (us-east-1, referencia)

| Concepto | Aurora Standard | Aurora I/O-Optimized |
|---|---|---|
| Cómputo, por ACU-hora | $0.12 | $0.16 |
| Almacenamiento, por GB-mes | $0.10 | $0.225 |
| Solicitudes de I/O, por millón | $0.20 | Incluido (sin cargo adicional) |
| Almacenamiento de backup excedente | $0.021 por GB-mes | $0.021 por GB-mes |

Ejemplo mensual (730 horas, us-east-1, Aurora Standard):
- 0.5 ACU constante (sin pausa): 0.5 × $0.12 × 730 = $43.80 al mes solo de cómputo.
- 1 ACU constante: $87.60 al mes.
- 2 ACU constante: $175.20 al mes.
- 0 ACU (pausado): $0 de cómputo, solo almacenamiento.

Descuentos: Database Savings Plans pueden reducir el costo de cómputo (aprox. $0.078 por ACU-hora con compromiso).

Aurora I/O-Optimizado tiene precios de instancia y almacenamiento un ~30 % más altos, pero no cobra I/O. Conviene cuando el gasto en I/O supera el 25 % del gasto total de Aurora.

## 4. Planes de pago

- **Pago por uso (On-Demand):** se paga por ACU-hora consumido, medido cada segundo. Sin cuota mínima ni compromiso.
- **Database Savings Plans:** compromiso de gasto por hora durante 1 o 3 años con descuentos aplicables a Aurora Serverless v2.
- **Auto-pausa a 0 ACU:** cuando está habilitado y la base está inactiva, no se cobra cómputo (sigue cobrándose almacenamiento).

## 5. Requisitos

- Versión de motor compatible con Serverless v2 (Aurora PostgreSQL o Aurora MySQL en versiones soportadas).
- Definir capacidad mínima y máxima de ACU por instancia (escritor y lectores).
- VPC, subnets y security groups del clúster de Aurora.
- Para auto-pausa a 0: versiones específicas del motor (ver sección 3).
- Rol de IAM para acceso al clúster si se requiere autenticación IAM.

## 6. Consideraciones para AllpaOrigen

Ventaja: costo variable según la carga real, ideal si las bases de datos del núcleo tienen periodos de inactividad; elimina la sobreaprovisionamiento de RDS tradicional. Desventaja: si una base de datos está activa la mayor parte del mes, Aurora Serverless v2 puede costar 3.5 veces más que una instancia RDS provisionada equivalente. Para diagnostico-service con cargas de análisis agroambiental esporádicas, puede ser adecuado; para auth-service y exped-service con tráfico constante, una instancia RDS provisionada podría ser más barata.

## 7. Referencia

Página oficial: https://aws.amazon.com/rds/aurora/serverless-pricing/
Documentación: https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.html