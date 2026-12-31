#!/bin/bash
set -e

# Instalar Docker y Docker Compose
yum update -y
yum install -y docker
systemctl start docker
systemctl enable docker
usermod -a -G docker ec2-user

# Instalar Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Crear directorio de la app
mkdir -p /home/ec2-user/app
cd /home/ec2-user/app

# Crear docker-compose.yml
cat > docker-compose.yml << 'COMPOSE_EOF'
services:
  web:
    image: fastapi-bookstore:1.0
    env_file: .env
    environment:
      - DOCKER_DATABASE_URL=postgresql://${WORKSHOP_POSTGRES_USER}:${WORKSHOP_POSTGRES_PASSWORD}@${RDS_HOST}:5432/${WORKSHOP_POSTGRES_DB}
    ports: ["8000:8000"]
    networks: [webnet]
    restart: unless-stopped

networks:
  webnet: { driver: bridge }
COMPOSE_EOF

# Crear .env para RDS externa
cat > .env << 'ENVEOF'
APP_PORT=8000
APP_HOST=0.0.0.0
WORKSHOP_POSTGRES_USER=bookdbadmin
WORKSHOP_POSTGRES_PASSWORD=changeme_secure_password
WORKSHOP_POSTGRES_DB=bookstore
POSTGRES_MASTER=postgres
POSTGRES_PASSWORD=changeme_master_password
IMAGE_VERSION=1.0
RDS_HOST=ape10-bookstore-db.cnwe0oyeyfaa.us-east-2.rds.amazonaws.com
ENVEOF

# Reemplazar placeholder con endpoint real de RDS
sed -i "s|ape10-bookstore-db.cnwe0oyeyfaa.us-east-2.rds.amazonaws.com|$RDS_ENDPOINT|g" .env

# Cargar imagen Docker
docker load -i /home/ec2-user/fastapi-bookstore-1.0.tar

# Levantar servicios
docker-compose up -d

echo "Despliegue completado" > /home/ec2-user/deploy.log
