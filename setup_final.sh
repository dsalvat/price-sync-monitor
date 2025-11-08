#!/bin/bash

echo "🚀 Configuración completa del sistema..."
echo ""

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

# 1. Detener todo
echo -e "${BLUE}Deteniendo servicios...${NC}"
docker-compose down

# 2. Levantar servicios
echo -e "${BLUE}Levantando servicios...${NC}"
docker-compose up -d
sleep 20

# 3. Crear archivo create_superuser.py
echo -e "${BLUE}Creando script de superusuario...${NC}"
cat > create_superuser.py << 'EOF'
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'price_sync.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(
        username='admin',
        email='admin@example.com',
        password='admin123'
    )
    print('Superusuario creado exitosamente')
else:
    print('Superusuario ya existe')
EOF

# 4. Copiar al contenedor
docker cp create_superuser.py $(docker-compose ps -q web):/app/

# 5. Crear migraciones
echo -e "${BLUE}Creando migraciones...${NC}"
docker-compose exec -T web python manage.py makemigrations

# 6. Aplicar migraciones
echo -e "${BLUE}Aplicando migraciones...${NC}"
docker-compose exec -T web python manage.py migrate

# 7. Crear superusuario
echo -e "${BLUE}Creando superusuario...${NC}"
docker-compose exec -T web python create_superuser.py

# 8. Cargar datos
echo -e "${BLUE}Cargando datos de ejemplo...${NC}"
docker-compose exec -T web python init_db.py

# 9. Verificar
echo ""
echo -e "${BLUE}Verificando instalacion...${NC}"
docker-compose exec -T web python manage.py shell -c "from sync_monitor.models import Store, TPV, PriceChange; print(f'Tiendas: {Store.objects.count()}'); print(f'TPVs: {TPV.objects.count()}'); print(f'Cambios: {PriceChange.objects.count()}')"

echo ""
echo -e "${GREEN}======================================${NC}"
echo -e "${GREEN}Instalacion completada${NC}"
echo -e "${GREEN}======================================${NC}"
echo ""
echo "Aplicacion:  http://localhost:8000"
echo "Admin:       http://localhost:8000/admin"
echo ""
echo "Usuario:  admin"
echo "Password: admin123"
echo ""
echo -e "${YELLOW}🛠️  Comandos útiles:${NC}"
echo "   Ver logs:              docker-compose logs -f web"
echo "   Detener servicios:     docker-compose down"
echo "   Reiniciar:             docker-compose restart"
echo "   Shell Django:          docker-compose exec web python manage.py shell"
echo ""
echo -e "${BLUE}🎉 ¡Disfruta del prototipo!${NC}"
echo ""

