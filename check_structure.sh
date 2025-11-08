#!/bin/bash

# Script para verificar la estructura del proyecto antes de iniciar

echo "🔍 Verificando estructura del proyecto..."
echo ""

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

errors=0
warnings=0

# Función para verificar archivo
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $1"
    else
        echo -e "${RED}✗${NC} $1 - FALTA"
        ((errors++))
    fi
}

# Función para verificar directorio
check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✓${NC} $1/"
    else
        echo -e "${YELLOW}⚠${NC} $1/ - No existe (se creará)"
        mkdir -p "$1"
        ((warnings++))
    fi
}

echo "📋 Archivos principales:"
check_file "manage.py"
check_file "docker-compose.yml"
check_file "Dockerfile"
check_file "requirements.txt"
check_file "init_db.py"

echo ""
echo "📁 Directorios:"
check_dir "price_sync"
check_dir "sync_monitor"
check_dir "templates"
check_dir "static"

echo ""
echo "⚙️  Configuración Django:"
check_file "price_sync/__init__.py"
check_file "price_sync/settings.py"
check_file "price_sync/urls.py"
check_file "price_sync/wsgi.py"
check_file "price_sync/asgi.py"

echo ""
echo "📦 Aplicación sync_monitor:"
check_file "sync_monitor/__init__.py"
check_file "sync_monitor/models.py"
check_file "sync_monitor/views.py"
check_file "sync_monitor/services.py"
check_file "sync_monitor/admin.py"
check_file "sync_monitor/apps.py"

echo ""
echo "🎨 Templates:"
check_file "templates/base.html"
check_file "templates/dashboard.html"
check_file "templates/price_changes_list.html"
check_file "templates/price_change_detail.html"
check_file "templates/stores_list.html"
check_file "templates/store_detail.html"
check_file "templates/tpv_detail.html"

echo ""
echo "════════════════════════════════════════"
if [ $errors -eq 0 ]; then
    echo -e "${GREEN}✓ Estructura verificada correctamente${NC}"
    if [ $warnings -gt 0 ]; then
        echo -e "${YELLOW}⚠ $warnings directorios fueron creados${NC}"
    fi
    echo "════════════════════════════════════════"
    echo ""
    echo "🚀 Puedes continuar con la instalación:"
    echo "   docker-compose build"
    echo "   docker-compose up -d"
    exit 0
else
    echo -e "${RED}✗ Faltan $errors archivos obligatorios${NC}"
    echo "════════════════════════════════════════"
    echo ""
    echo "📝 Por favor, copia los archivos faltantes desde los artefactos."
    exit 1
fi