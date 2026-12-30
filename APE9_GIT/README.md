# APE 9 - Manejo de Recursos en la Nube

Guía APE N.º 9 — Unidad 02: Contenedores Docker Multi-stage y Orquestación con Docker Compose

## Descripción

Aplicación Book Management API (FastAPI + PostgreSQL) empaquetada con Dockerfile multi-stage y orquestada con Docker Compose. Incluye CRUD completo, healthchecks, persistencia de datos y configuración lista para despliegue en AWS (base para APE 10).

## Stack

- **Backend:** FastAPI 0.139, Python 3.11, Uvicorn
- **Base de datos:** PostgreSQL 15 Alpine
- **ORM:** SQLAlchemy 2.0 + psycopg2
- **Plantillas:** Jinja2 3.0 + Bootstrap 5 (CDN)
- **Contenedores:** Docker multi-stage, Docker Compose

## Estructura

```
.
├── Dockerfile                 # Multi-stage optimizado (builder + runner)
├── docker-compose.yml         # Orquestación: web + db
├── .env.example               # Plantilla de variables de entorno
├── .gitignore
└── server/
    ├── db/
    │   └── init.sh           # Inicialización PostgreSQL
    └── general/
        ├── requirements.txt  # Dependencias pinned
        └── app/
            ├── main.py       # FastAPI + endpoints CRUD
            ├── models.py     # Modelo SQLAlchemy Book
            ├── connect.py    # Conexión BD con retry
            └── templates/    # 7 plantillas Jinja2
```

## Uso rápido

```bash
# Clonar y configurar
git clone <repo-url>
cd ape9
cp .env.example .env
# Editar .env con passwords seguros

# Construir y levantar
docker-compose up --build -d

# Verificar
curl http://localhost:8000/        # HTML
curl http://localhost:8000/docs    # Swagger UI

# Logs
docker-compose logs -f web

# Limpiar (volúmenes persisten)
docker-compose down
docker-compose down -v  # elimina volúmenes también
```

## Variables de entorno (.env.example)

```
APP_PORT=8000
APP_HOST=0.0.0.0
WORKSHOP_POSTGRES_USER=bookdbadmin
WORKSHOP_POSTGRES_PASSWORD=changeme_secure_password
WORKSHOP_POSTGRES_DB=bookstore
POSTGRES_MASTER=postgres
POSTGRES_PASSWORD=changeme_master_password
DOCKER_DATABASE_URL=postgresql://bookdbadmin:changeme_secure_password@db:5432/bookstore
IMAGE_VERSION=1.0
```

## Características técnicas

- **Dockerfile multi-stage:** Builder compila wheels con dependencias de sistema; runner imagen mínima con solo libpq5, usuario no-root (appuser), ENTRYPOINT fijo + CMD sobrescribible
- **Docker Compose:** Red aislada (webnet), volumen named (postgres_data), healthcheck pg_isready, depends_on condition: service_healthy, restart unless-stopped
- **Seguridad:** Sin secretos en imagen, .env en gitignore, usuario no-root, DB no expuesta en host
- **Reproducibilidad:** Build determinístico, tag versionado (IMAGE_VERSION), clonado limpio funcional

## Endpoints CRUD

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | / | Página principal |
| GET | /create_book | Formulario crear libro |
| POST | /books | Crear libro |
| GET | /books | Listar libros |
| GET | /books/{id} | Ver detalle |
| GET | /books/{id}/update | Formulario actualizar |
| POST | /books/{id}/update | Actualizar libro |
| GET | /books/{id}/delete | Eliminar libro |
| GET | /docs | Swagger UI |
| GET | /openapi.json | Especificación OpenAPI |

## Tamaños de imagen

| Variante | Tamaño disco | Contenido |
|----------|--------------|-----------|
| Baseline (original) | 294 MB | 75.9 MB |
| Single-stage | 261 MB | 63.3 MB |
| Multi-stage optimizado | 283 MB | 73.1 MB |
| Final (producción) | 283 MB | 73.0 MB |

## Autor

Isaac Cartuche — Universidad Nacional de Loja, Carrera en Computación, 6º A