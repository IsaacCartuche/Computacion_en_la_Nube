# APE 10 — Despliegue en AWS (Laboratorio Integrador)

Despliegue de la aplicación **Book Management API** (FastAPI + PostgreSQL) sobre infraestructura virtualizada en AWS: VPC, EC2 (subred pública) y RDS PostgreSQL (subred privada).

---

## 1. Arquitectura Desplegada

![Topología AWS — VPC, EC2, RDS, NAT Gateway, Security Groups](./arquitectura_aws.png)

**Componentes:**

| Recurso | Detalle |
|---------|---------|
| **Región** | us-east-2 (Ohio) |
| **VPC** | 10.0.0.0/16, 2 AZs (us-east-2a, us-east-2b) |
| **Subred pública** | 10.0.1.0/24, 10.0.2.0/24 (con IP pública automática) |
| **Subred privada** | 10.0.11.0/24, 10.0.12.0/24 (sin IP pública) |
| **Internet Gateway** | igw-0f2b5f812582d1e4e |
| **NAT Gateway** | nat-05850bbf4b824e94c (subred pública A) |
| **EC2 (Aplicación)** | t3.micro, Amazon Linux 2023, IP: 3.22.181.253 |
| **RDS (Base de datos)** | db.t3.micro, PostgreSQL 15.20, Multi-AZ |
| **Base de datos** | `bookstore`, usuario `bookdbadmin` |
| **Security Group EC2** | Puertos 22 (SSH) y 8000 (HTTP) desde 0.0.0.0/0 |
| **Security Group RDS** | Puerto 5432 solo desde SG de EC2 |

---

## 2. Estructura del Repositorio

```
ape10/
├── README.md                     # Este archivo
├── Dockerfile                    # Multi-stage optimizado (FastAPI + PostgreSQL)
├── docker-compose.yml            # Orquestación local (web + db)
├── .env.example                  # Plantilla de variables de entorno
├── .dockerignore                 # Archivos a excluir del build
├── user_data.sh                  # Script de automatización para EC2
├── arquitectura_aws.png          # Diagrama de topología con iconos AWS
└── server/
    ├── db/
    │   └── init.sh               # Script de inicialización PostgreSQL
    └── general/
        ├── requirements.txt      # Dependencias Python (pinned)
        └── app/
            ├── main.py           # FastAPI + endpoints CRUD
            ├── models.py         # Modelo SQLAlchemy Book
            ├── connect.py        # Conexión a BD con retry logic
            └── templates/        # Plantillas Jinja2 (HTML + Bootstrap)
```

---

## 3. Despliegue en AWS

### 3.1 Infraestructura creada

La infraestructura se desplegó en la consola AWS y mediante CLI:

1. **VPC** con CIDR `10.0.0.0/16` en `us-east-2`
2. **4 subredes**: 2 públicas (con IP pública automática), 2 privadas
3. **Internet Gateway** adjunto a la VPC
4. **NAT Gateway** en subred pública A para salida a Internet desde privadas
5. **Tablas de rutas**: pública → IGW, privada → NAT Gateway
6. **Security Groups**: EC2 (puerto 22, 8000), RDS (puerto 5432 solo desde SG EC2)
7. **DB Subnet Group**: subredes privadas A y B
8. **RDS PostgreSQL 15.20**: `db.t3.micro`, 20 GB GP2, no públicamente accesible
9. **EC2 Amazon Linux 2023**: `t3.micro`, con User Data para instalar Docker y levantar la app

### 3.2 Automatización (User Data)

El archivo `user_data.sh` se ejecuta al lanzar la instancia EC2 y:

- Instala Docker y Docker Compose
- Carga la imagen `fastapi-bookstore:1.0.tar`
- Genera `docker-compose.yml` y `.env` con el endpoint de RDS
- Levanta el contenedor en el puerto 8000

---

## 4. Variables de Entorno

Copiar `.env.example` a `.env` y editar los valores:

```bash
cp .env.example .env
```

El archivo `.env.example` contiene placeholders (`changeme_*`) que deben cambiarse en producción. Nunca commitear secretos reales.

---

## 5. Acceso a la Aplicación Desplegada

La aplicación está operativa en AWS. Puede verificarse directamente sin necesidad de credenciales:

| Servicio | URL | Descripción |
|----------|-----|-------------|
| **Aplicación principal** | http://3.22.181.253:8000/ | Página principal (Book Management App) |
| **Swagger UI** | http://3.22.181.253:8000/docs | Documentación OpenAPI interactiva |
| **OpenAPI JSON** | http://3.22.181.253:8000/openapi.json | Esquema de la API en JSON |
| **Listar libros** | http://3.22.181.253:8000/books | Libros persistidos en RDS |
| **SSH (administración)** | `ssh -i ape10-key.pem ec2-user@3.22.181.253` | Acceso a la instancia EC2 |

**Nota:** Los enlaces permanecen activos mientras la instancia EC2 se mantenga en ejecución. Los enlaces no requieren autenticación para acceder a la interfaz web ni a la documentación Swagger.

---

## 6. Verificación Funcional (End-to-End)

Todos los endpoints CRUD fueron probados:

| Operación | Método | Endpoint | Resultado |
|-----------|--------|----------|-----------|
| Página principal | GET | `/` | 200 OK |
| Swagger UI | GET | `/docs` | 200 OK |
| Listar libros | GET | `/books` | 200 OK |
| Crear libro | POST | `/books` | 303 Redirect |
| Ver detalle | GET | `/books/{id}` | 200 OK |
| Actualizar | POST | `/books/{id}/update` | 303 Redirect |
| Eliminar | GET | `/books/{id}/delete` | 200 OK |

**Verificación directa en RDS:**
```bash
psql -h ape10-bookstore-db.cnwe0oyeyfaa.us-east-2.rds.amazonaws.com \
     -U bookdbadmin -d bookstore -c "SELECT * FROM books;"
```

**Aislamiento de RDS:** La base de datos no es accesible desde Internet (timeout de conexión), solo desde la instancia EC2 mediante Security Group grupo-a-grupo.

---

## 7. Métricas de Consumo de Recursos

| Contenedor | CPU | Memoria | Red I/O |
|------------|-----|---------|---------|
| `app-web-1` | 0.14% | 63.9 MiB / 913.1 MiB | 21.6 kB / 24.2 kB |

---

## 8. Estimación de Costos Mensuales (us-east-2)

| Servicio | Especificación | Costo USD/mes |
|----------|----------------|---------------|
| EC2 | t3.micro (Linux) | ~$8.50 |
| RDS | db.t3.micro, 20 GB GP2, Single-AZ | ~$18.00 |
| NAT Gateway | 1 AZ, 730 hrs + procesamiento | ~$45.00 |
| Elastic IP | 1 EIP asociada a NAT | ~$3.60 |
| **Total estimado** | | **~$75.10** |
| **Con AWS Free Tier** | EC2 + RDS gratis (12 meses) | **~$48.60** |

---

## 9. Principios Éticos (R3)

| Principio | Aplicación en la infraestructura |
|-----------|----------------------------------|
| **Solidaridad** | Uso eficiente de recursos compartidos (VPC, NAT Gateway) permitiendo mayor densidad de workloads |
| **Transparencia** | Imagen Docker inmutable, Dockerfile documentado, topología documentada con diagramas y capturas de consola |
| **Responsabilidad** | Security Groups con principio de menor privilegio, usuario no-root en contenedor, RDS sin acceso público |
| **Honestidad** | Versionado de imagen (`IMAGE_VERSION`), costos estimados realistas, sin promesas de gratuidad indefinida |

---

## 10. Repositorios Relacionados

- **APE 9 (Imagen base):** https://github.com/IsaacCartuche/Computacion_en_la_Nube/tree/main/APE9_GIT
- **APE 10 (Despliegue AWS):** Este repositorio (entrega local)

---

## 11. Conclusiones

El laboratorio integrador APE 10 demuestra:

1. **Despliegue funcional end-to-end:** La aplicación opera en EC2 conectada a RDS, respondiendo a todas las operaciones CRUD vía HTTP.
2. **Aislamiento correcto de la capa de datos:** RDS reside en subredes privadas sin IP pública, accesible únicamente desde el SG de EC2.
3. **Topología documentada:** VPC con subredes públicas/privadas en 2 AZs, IGW, NAT Gateway, tablas de rutas, Security Groups con principio de menor privilegio.
4. **Estimación de costos:** Desglose mensual por servicio (~$75.10 estándar, ~$48.60 con Free Tier).

---

**Autor:** Isaac Cartuche — Universidad Nacional de Loja, Carrera en Computación, 6º A  
**Fecha:** Diciembre 2026