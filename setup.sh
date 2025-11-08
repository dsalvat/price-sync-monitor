#!/bin/bash

# Script de instalación automática del Sistema de Sincronización de Precios
# Ejecutar con: bash setup.sh

set -e

echo "🚀 Iniciando instalación del Sistema de Sincronización de Precios..."
echo ""

# Colores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado. Por favor, instala Docker primero."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose no está instalado. Por favor, instala Docker Compose primero."
    exit 1
fi

echo -e "${GREEN}✓${NC} Docker y Docker Compose detectados"
echo ""

# Crear estructura de directorios
echo -e "${BLUE}📁 Creando estructura de directorios...${NC}"
mkdir -p price_sync sync_monitor templates static

# Crear archivos __init__.py
touch price_sync/__init__.py
touch sync_monitor/__init__.py

echo -e "${GREEN}✓${NC} Estructura de directorios creada"
echo ""

# Crear sync_monitor/apps.py
echo -e "${BLUE}📝 Creando archivos de configuración...${NC}"
cat > sync_monitor/apps.py << 'EOF'
from django.apps import AppConfig

class SyncMonitorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sync_monitor'
    verbose_name = 'Monitor de Sincronización'
EOF

# Crear price_sync/wsgi.py
cat > price_sync/wsgi.py << 'EOF'
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'price_sync.settings')
application = get_wsgi_application()
EOF

# Crear price_sync/asgi.py
cat > price_sync/asgi.py << 'EOF'
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'price_sync.settings')
application = get_asgi_application()
EOF

# Crear manage.py
cat > manage.py << 'EOF'
#!/usr/bin/env python
import os
import sys

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'price_sync.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
EOF
chmod +x manage.py

# Crear .env
cat > .env << 'EOF'
# Base de datos
DB_NAME=price_sync_db
DB_USER=priceadmin
DB_PASSWORD=priceadmin123
DB_HOST=db
DB_PORT=5432

# Django
SECRET_KEY=django-insecure-dev-key-$(openssl rand -hex 32)
DEBUG=True

# BigQuery (configurar cuando se implemente)
BIGQUERY_PROJECT_ID=your-project-id
BIGQUERY_DATASET=price_changes
BIGQUERY_TABLE=sap_prices

# Comerzzia (configurar cuando se implemente)
COMERZZIA_BACKOFFICE_URL=http://backoffice.local:8080
COMERZZIA_API_KEY=your-api-key
EOF

echo -e "${GREEN}✓${NC} Archivos de configuración creados"
echo ""

# Crear .gitignore
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Django
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal
/staticfiles/
/media/

# Docker
.dockerignore

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Environment
.env
.env.local

# OS
.DS_Store
Thumbs.db
EOF

echo -e "${GREEN}✓${NC} .gitignore creado"
echo ""

# Construir y levantar contenedores
echo -e "${BLUE}🐳 Construyendo contenedores Docker...${NC}"
echo "Esto puede tardar unos minutos la primera vez..."
docker-compose build

echo ""
echo -e "${BLUE}🚀 Levantando servicios...${NC}"
docker-compose up -d

echo ""
echo -e "${BLUE}⏳ Esperando a que PostgreSQL esté listo...${NC}"
sleep 10

# Ejecutar migraciones
echo ""
echo -e "${BLUE}📊 Ejecutando migraciones de base de datos...${NC}"
docker-compose exec -T web python manage.py makemigrations
docker-compose exec -T web python manage.py migrate

echo ""
echo -e "${BLUE}👤 Creando superusuario...${NC}"
echo "Por favor, introduce los datos del administrador:"
docker-compose exec web python manage.py createsuperuser

# Cargar datos de ejemplo
echo ""
echo -e "${BLUE}📦 Cargando datos de ejemplo...${NC}"
docker-compose exec -T web python init_db.py

# Recopilar archivos estáticos
echo ""
echo -e "${BLUE}📁 Recopilando archivos estáticos...${NC}"
docker-compose exec -T web python manage.py collectstatic --noinput

echo ""
echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✓ ¡Instalación completada con éxito!${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
echo ""
echo -e "${YELLOW}📌 Información importante:${NC}"
echo ""
echo "   🌐 Aplicación web:      http://localhost:8000"
echo "   🔧 Panel admin:         http://localhost:8000/admin"
echo ""
echo -e "${YELLOW}📊 Datos de ejemplo cargados:${NC}"
echo "   • 3 Tiendas (Barcelona, Madrid, Valencia)"
echo "   • 6 TPVs distribuidos en las tiendas"
echo "   • 3 Cambios de precio de ejemplo"
echo ""
echo -e "${YELLOW}🛠️  Comandos útiles:${NC}"
echo "   Ver logs:              docker-compose logs -f web"
echo "   Detener servicios:     docker-compose down"
echo "   Reiniciar:             docker-compose restart"
echo "   Shell Django:          docker-compose exec web python manage.py shell"
echo ""
echo -e "${BLUE}🎉 ¡Disfruta del prototipo!${NC}"
echo ""