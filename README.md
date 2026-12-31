# APE 9 y APE 10 — Manejo de Recursos en la Nube

**Curso:** Teoría de Autómatas y Computabilidad Avanzada — Unidad 02  
**Autor:** Isaac Cartuche — Universidad Nacional de Loja, Carrera en Computación, 6º A  
**Fecha:** Diciembre 2026

---

## 1. Resumen de entregables

| APE | Objetivo | Estado | Repositorio |
|-----|----------|--------|-------------|
| **APE 9** | Empaquetar aplicación multicapa en contenedores Docker multi-stage y orquestar con Docker Compose | Completado | `~/Documents/nube/APE9/` |
| **APE 10** | Desplegar la aplicación del APE 9 sobre infraestructura AWS (VPC, EC2, RDS) | Completado | `~/Documents/nube/APE10_github/` (local, no subido a GitHub) |

---

## 2. Aplicación desplegada (APE 10 en AWS)

La aplicación **Book Management API** está operativa en la instancia EC2 de AWS y puede verificarse directamente sin credenciales:

| Servicio | URL | Descripción |
|----------|-----|-------------|
| Aplicación principal | http://3.22.181.253:8000/ | Página principal (Book Management App) |
| Swagger UI | http://3.22.181.253:8000/docs | Documentación OpenAPI interactiva |
| OpenAPI JSON | http://3.22.181.253:8000/openapi.json | Esquema de la API en JSON |
| Listar libros | http://3.22.181.253:8000/books | Libros persistidos en RDS |
| SSH (administración) | `ssh -i ape10-key.pem ec2-user@3.22.181.253` | Acceso a la instancia EC2 |

**Nota:** Los enlaces permanecen activos mientras la instancia EC2 se mantenga en ejecución. No se requiere autenticación para la interfaz web ni Swagger.

---

## 3. Arquitectura (APE 10)

```
Internet
    |
    v
+-------------------------------------------------+
| VPC: 10.0.0.0/16 (us-east-2)                    |
|  +------------------+  +----------------------+ |
|  | Subnet Publica A |  | Subnet Publica B     | |
|  | 10.0.1.0/24      |  | 10.0.2.0/24          | |
|  | EC2 t3.micro     |  | (reserva)            | |
|  | IP: 3.22.181.253 |  |                      | |
|  +------+-----------+  +----------------------+ |
|         |                                        |
|         v                                        |
|  +------------------+                           |
|  | Internet GW      |                           |
|  | igw-0f2b5f812582 |                           |
|  +------+-----------+                           |
|         |                                        |
|  +------+-----------+                           |
|  | NAT Gateway      |                           |
|  | nat-05850bbf4b82 |                           |
|  +------+-----------+                           |
|         |                                        |
|  +------+-----------+  +----------------------+ |
|  | Subnet Privada A |  | Subnet Privada B     | |
|  | 10.0.11.0/24     |  | 10.0.12.0/24         | |
|  | RDS Primary      |  | RDS Standby (AZ)     | |
|  +------------------+  +----------------------+ |
+-------------------------------------------------+
```

**Componentes clave:**

| Recurso | Detalle |
|---------|---------|
| Región | us-east-2 (Ohio) |
| VPC | 10.0.0.0/16, 2 AZs (us-east-2a, us-east-2b) |
| EC2 | t3.micro, Amazon Linux 2023, IP pública 3.22.181.253 |
| RDS | db.t3.micro, PostgreSQL 15.20, subredes privadas |
| Security Group EC2 | Puertos 22 (SSH) y 8000 (HTTP) desde 0.0.0.0/0 |
| Security Group RDS | Puerto 5432 solo desde SG de EC2 |

---

## 4. Estructura de los repositorios

### APE 9 (`~/Documents/nube/APE9/`)

```
ape9/
├── Dockerfile                    # Multi-stage optimizado (builder + runner)
├── docker-compose.yml            # Orquestación: web + db
├── .env.example                  # Plantilla de variables de entorno
├── .gitignore                    # Archivos excluidos de git
├── Dockerfile.single-stage       # Versión single-stage para comparación
├── generate_pdf.py               # Script para generar PDF
├── APE9_Informe_Laboratorio.tex  # Fuente LaTeX del informe
├── APE9_Informe_Laboratorio.pdf  # Informe compilado (20 páginas)
├── README.md                     # Documentación del proyecto
└── server/
    ├── db/
    │   └── init.sh               # Inicialización PostgreSQL
    └── general/
        ├── requirements.txt      # Dependencias Python
        └── app/
            ├── main.py           # FastAPI + endpoints CRUD
            ├── models.py         # Modelo SQLAlchemy Book
            ├── connect.py        # Conexión a BD con retry
            └── templates/        # 7 plantillas Jinja2
```

**Evidencias en `evidencias/`:** 13 capturas PNG (Dockerfile, build, tamaños, red, volúmenes, healthcheck, env/ENTRYPOINT, puertos, CRUD, logs/exec, persistencia, reproducibilidad, análisis contenedor vs VM).

### APE 10 (`~/Documents/nube/APE10_github/`)

```
ape10/
├── README.md                     # Documentación del despliegue AWS
├── Dockerfile                    # Multi-stage optimizado
├── docker-compose.yml            # Orquestación local
├── .env.example                  # Plantilla de variables de entorno
├── .dockerignore                 # Exclusiones de build
├── .gitignore                    # Exclusiones de git
├── user_data.sh                  # Script de automatización EC2
├── arquitectura_aws.png          # Diagrama de topología AWS
└── server/
    ├── db/
    │   └── init.sh               # Script de inicialización PostgreSQL
    └── general/
        ├── requirements.txt      # Dependencias Python
        └── app/
            ├── main.py           # FastAPI + endpoints CRUD
            ├── models.py         # Modelo SQLAlchemy Book
            ├── connect.py        # Conexión a BD con retry
            └── templates/        # 7 plantillas Jinja2
```

**Evidencias en `evidencias/ConsolaAWS/`:** 7 capturas PNG (VPC, Subnets, InternetGateway, NAT_Gateway, Route_Tables, InstanciaEC2, Database).

---

## 5. Repositorios GitHub

| Proyecto | URL |
|----------|-----|
| APE 9 (Imagen base) | https://github.com/IsaacCartuche/Computacion_en_la_Nube/tree/main/APE9_GIT |
| APE 10 (Despliegue AWS) | Entrega local (no subido a GitHub) |

---

## 6. Cómo ejecutar localmente (APE 9)

```bash
# Clonar el repositorio
cd ~/Documents/nube/APE9

# Configurar variables de entorno
cp .env.example .env
# Editar .env con passwords seguros

# Construir y levantar
docker-compose up --build -d

# Verificar
curl http://localhost:8000/        # HTML
curl http://localhost:8000/docs    # Swagger UI

# Logs
docker-compose logs -f web

# Limpiar
docker-compose down -v
```

---

## 7. Estimación de costos mensuales (APE 10, us-east-2)

| Servicio | Especificación | Costo USD/mes |
|----------|----------------|---------------|
| EC2 | t3.micro | ~$8.50 |
| RDS | db.t3.micro, 20 GB GP2 | ~$18.00 |
| NAT Gateway | 1 AZ | ~$45.00 |
| Elastic IP | 1 EIP | ~$3.60 |
| **Total estimado** | | **~$75.10** |
| **Con AWS Free Tier** | EC2 + RDS gratis | **~$48.60** |

---

## 8. Principios éticos (R3)

| Principio | Aplicación |
|-----------|------------|
| Solidaridad | Uso eficiente de recursos compartidos (VPC, NAT Gateway) |
| Transparencia | Imagen inmutable, Dockerfile documentado, topología documentada |
| Responsabilidad | Security Groups con mínimo privilegio, usuario no-root, RDS sin acceso público |
| Honestidad | Versionado de imagen, costos estimados realistas |

---

## 9. Conclusiones

El trabajo demuestra el empaquetado profesional de una aplicación multicapa mediante Docker multi-stage, la orquestación con Docker Compose, y el despliegue en infraestructura virtualizada AWS con aislamiento de red adecuado. La imagen final de 73 MB es reproducible, auditable y lista para producción. La aplicación está operativa y verificable en http://3.22.181.253:8000/.

Operation interrupted: waiting for model response (1.8s elapsed).
