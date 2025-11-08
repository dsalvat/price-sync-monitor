.PHONY: help build up down restart logs shell migrate createsuperuser loaddata clean reset

help:
	@echo "═══════════════════════════════════════════════════════"
	@echo "Sistema de Sincronización de Precios - Comandos Make"
	@echo "═══════════════════════════════════════════════════════"
	@echo ""
	@echo "Comandos disponibles:"
	@echo ""
	@echo "  make build           - Construir contenedores Docker"
	@echo "  make up              - Levantar servicios"
	@echo "  make down            - Detener y eliminar contenedores"
	@echo "  make restart         - Reiniciar servicios"
	@echo "  make logs            - Ver logs en tiempo real"
	@echo "  make shell           - Acceder al shell de Django"
	@echo "  make dbshell         - Acceder al shell de PostgreSQL"
	@echo "  make migrate         - Ejecutar migraciones"
	@echo "  make makemigrations  - Crear nuevas migraciones"
	@echo "  make createsuperuser - Crear superusuario"
	@echo "  make loaddata        - Cargar datos de ejemplo"
	@echo "  make clean           - Limpiar contenedores y volúmenes"
	@echo "  make reset           - Reset completo (¡borra todo!)"
	@echo "  make install         - Instalación completa automática"
	@echo ""

build:
	@echo "🐳 Construyendo contenedores..."
	docker-compose build

up:
	@echo "🚀 Levantando servicios..."
	docker-compose up -d
	@echo "✓ Servicios levantados"
	@echo "📍 Aplicación: http://localhost:8000"
	@echo "📍 Admin: http://localhost:8000/admin"

down:
	@echo "⏸️  Deteniendo servicios..."
	docker-compose down
	@echo "✓ Servicios detenidos"

restart:
	@echo "🔄 Reiniciando servicios..."
	docker-compose restart
	@echo "✓ Servicios reiniciados"

logs:
	@echo "📋 Mostrando logs (Ctrl+C para salir)..."
	docker-compose logs -f

logs-web:
	@echo "📋 Mostrando logs del servidor web..."
	docker-compose logs -f web

shell:
	@echo "🐚 Accediendo al shell de Django..."
	docker-compose exec web python manage.py shell

dbshell:
	@echo "🗄️  Accediendo al shell de PostgreSQL..."
	docker-compose exec db psql -U priceadmin -d price_sync_db

migrate:
	@echo "📊 Ejecutando migraciones..."
	docker-compose exec web python manage.py migrate
	@echo "✓ Migraciones aplicadas"

makemigrations:
	@echo "📝 Creando migraciones..."
	docker-compose exec web python manage.py makemigrations
	@echo "✓ Migraciones creadas"

createsuperuser:
	@echo "👤 Creando superusuario..."
	docker-compose exec web python manage.py createsuperuser

loaddata:
	@echo "📦 Cargando datos de ejemplo..."
	docker-compose exec web python init_db.py
	@echo "✓ Datos cargados"

clean:
	@echo "🧹 Limpiando contenedores..."
	docker-compose down
	@echo "✓ Contenedores eliminados"

reset:
	@echo "⚠️  ADVERTENCIA: Esto eliminará TODOS los datos"
	@read -p "¿Estás seguro? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		echo "🗑️  Eliminando todo..."; \
		docker-compose down -v; \
		echo "✓ Reset completo"; \
	else \
		echo "❌ Operación cancelada"; \
	fi

install: build
	@echo "🚀 Instalación completa..."
	@make up
	@echo "⏳ Esperando a PostgreSQL..."
	@sleep 10
	@make makemigrations
	@make migrate
	@echo ""
	@echo "👤 Ahora crea un superusuario:"
	@make createsuperuser
	@echo ""
	@make loaddata
	@echo ""
	@echo "═══════════════════════════════════════════════════════"
	@echo "✓ Instalación completada"
	@echo "═══════════════════════════════════════════════════════"
	@echo ""
	@echo "📍 Aplicación: http://localhost:8000"
	@echo "📍 Admin: http://localhost:8000/admin"
	@echo ""

status:
	@echo "📊 Estado de los servicios:"
	@docker-compose ps

stop:
	@echo "⏸️  Deteniendo servicios..."
	docker-compose stop
	@echo "✓ Servicios detenidos (datos preservados)"

start:
	@echo "▶️  Iniciando servicios..."
	docker-compose start
	@echo "✓ Servicios iniciados"

ps:
	@docker-compose ps

test:
	@echo "🧪 Ejecutando tests..."
	docker-compose exec web python manage.py test

collectstatic:
	@echo "📁 Recopilando archivos estáticos..."
	docker-compose exec web python manage.py collectstatic --noinput
	@echo "✓ Archivos estáticos recopilados"