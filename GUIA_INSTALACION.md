# 📘 Guía de Instalación Completa - Sistema de Sincronización de Precios

Esta guía te llevará paso a paso desde cero hasta tener el sistema funcionando completamente.

## 📋 Requisitos Previos

Antes de comenzar, asegúrate de tener instalado:

- **Docker Desktop** (Windows/Mac) o **Docker Engine** (Linux)
- **Docker Compose** (normalmente viene incluido con Docker Desktop)
- **Git** (opcional, para clonar repositorios)

### Verificar instalación de Docker

```bash
docker --version
# Debería mostrar algo como: Docker version 20.10.x

docker-compose --version
# Debería mostrar algo como: docker-compose version 1.29.x
```

---

## 🚀 Opción 1: Instalación Automática (Recomendada)

### Paso 1: Crear directorio del proyecto

```bash
mkdir price-sync-monitor
cd price-sync-monitor
```

### Paso 2: Descargar todos los archivos

Copia todos los archivos proporcionados en los artefactos anteriores en este directorio:

**Archivos en la raíz:**
- `docker-compose.yml`
- `Dockerfile`
- `requirements.txt`
- `init_db.py`
- `setup.sh`
- `README.md`

**Carpeta `price_sync/`:**
- `__init__.py` (archivo vacío)
- `settings.py`
- `urls.py`
- `wsgi.py`
- `asgi.py`

**Carpeta `sync_monitor/`:**
- `__init__.py` (archivo vacío)
- `models.py`
- `views.py`
- `services.py`
- `admin.py`
- `apps.py`

**Carpeta `templates/`:**
- `base.html`
- `dashboard.html`
- `price_changes_list.html`
- `price_change_detail.html`
- `stores_list.html`
- `store_detail.html`
- `tpv_detail.html`

### Paso 3: Ejecutar script de instalación

```bash
chmod +x setup.sh
./setup.sh
```

El script automáticamente:
1. ✅ Creará la estructura de directorios
2. ✅ Generará archivos de configuración
3. ✅ Construirá los contenedores Docker
4. ✅ Levantará los servicios
5. ✅ Ejecutará las migraciones
6. ✅ Te pedirá crear un superusuario
7. ✅ Cargará datos de ejemplo

### Paso 4: ¡Listo!

Accede a: http://localhost:8000

---

## 🔧 Opción 2: Instalación Manual

Si prefieres hacerlo paso a paso o el script automático da problemas:

### Paso 1: Crear estructura de directorios

```bash
mkdir price-sync-monitor
cd price-sync-monitor

# Crear subdirectorios
mkdir -p price_sync sync_monitor templates static
```

### Paso 2: Crear archivos de configuración básicos

#### Crear `price_sync/__init__.py`
```bash
touch price_sync/__init__.py
```

#### Crear `sync_monitor/__init__.py`
```bash
touch sync_monitor/__init__.py
```

#### Crear `sync_monitor/apps.py`
```python
from django.apps import AppConfig

class SyncMonitorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sync_monitor'
    verbose_name = 'Monitor de Sincronización'
```

#### Crear `price_sync/wsgi.py`
```python
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'price_sync.settings')
application = get_wsgi_application()
```

#### Crear `price_sync/asgi.py`
```python
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'price_sync.settings')
application = get_asgi_application()
```

#### Crear `manage.py`
```python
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
```

```bash
chmod +x manage.py
```

### Paso 3: Copiar archivos principales

Copia los siguientes archivos de los artefactos a sus ubicaciones:

1. `docker-compose.yml` → raíz
2. `Dockerfile` → raíz
3. `requirements.txt` → raíz
4. `init_db.py` → raíz
5. `price_sync/settings.py`
6. `price_sync/urls.py`
7. `sync_monitor/models.py`
8. `sync_monitor/views.py`
9. `sync_monitor/services.py`
10. `sync_monitor/admin.py`
11. Todas las plantillas HTML en `templates/`

### Paso 4: Construir contenedores

```bash
docker-compose build
```

**Nota:** Esto puede tardar 5-10 minutos la primera vez.

### Paso 5: Levantar servicios

```bash
docker-compose up -d
```

Verifica que están corriendo:
```bash
docker-compose ps
```

Deberías ver algo como:
```
NAME                COMMAND                  STATUS              PORTS
price-sync-web-1    "python manage.py ru…"   Up                  0.0.0.0:8000->8000/tcp
price-sync-db-1     "docker-entrypoint.s…"   Up                  0.0.0.0:5432->5432/tcp
```

### Paso 6: Esperar a que PostgreSQL esté listo

```bash
# Espera 10-15 segundos
sleep 15
```

### Paso 7: Ejecutar migraciones

```bash
# Crear archivos de migración
docker-compose exec web python manage.py makemigrations

# Aplicar migraciones
docker-compose exec web python manage.py migrate
```

### Paso 8: Crear superusuario

```bash
docker-compose exec web python manage.py createsuperuser
```

Te pedirá:
- Username (ej: admin)
- Email (ej: admin@example.com)
- Password (mínimo 8 caracteres)

### Paso 9: Cargar datos de ejemplo

```bash
docker-compose exec web python init_db.py
```

### Paso 10: Verificar instalación

Accede a http://localhost:8000

Deberías ver el dashboard con:
- 3 tiendas (Barcelona, Madrid, Valencia)
- 6 TPVs distribuidos
- 3 cambios de precio de ejemplo

---

## 🔍 Verificación de la Instalación

### 1. Verificar que los servicios están corriendo

```bash
docker-compose ps
```

### 2. Ver logs

```bash
# Ver logs del servidor web
docker-compose logs web

# Ver logs en tiempo real
docker-compose logs -f web
```

### 3. Verificar datos en base de datos

```bash
docker-compose exec web python manage.py shell

# Dentro del shell:
from sync_monitor.models import Store, TPV, PriceChange
print(f"Tiendas: {Store.objects.count()}")
print(f"TPVs: {TPV.objects.count()}")
print(f"Cambios: {PriceChange.objects.count()}")
exit()
```

---

## 🎯 Primeros Pasos en la Aplicación

### 1. Explorar el Dashboard

- Ve a http://localhost:8000
- Verás el resumen general con estadísticas
- Observa los semáforos de las tiendas

### 2. Panel de Administración

- Ve a http://localhost:8000/admin
- Login con el superusuario creado
- Desde aquí puedes crear/editar tiendas y TPVs

### 3. Gestionar Cambios de Precio

**Verificar nuevos cambios:**
1. Click en "Cambios de Precio" en el menú
2. Click en "🔍 Verificar Nuevos Cambios"
3. Se creará un cambio de ejemplo

**Aprobar y enviar:**
1. Click en "Ver Detalle" de un cambio pendiente
2. Click en "✓ Aprobar y Enviar a Back Office"
3. Una vez aprobado, click en "📡 Enviar a Todos los TPVs"

### 4. Monitorizar Tiendas

**Ver estado general:**
1. Click en "Tiendas" en el menú
2. Observa los semáforos:
   - 🟢 Verde = Todos sincronizados
   - 🟡 Amarillo = Parcialmente sincronizado
   - 🔴 Rojo = Sin sincronizar

**Ver detalle de tienda:**
1. Click en "Ver TPVs" de cualquier tienda
2. Verás todos los TPVs de esa tienda
3. Click en "Ver Detalle" de un TPV para ver su historial

---

## 🛠️ Comandos Útiles

### Gestión de contenedores

```bash
# Detener servicios (mantiene datos)
docker-compose stop

# Iniciar servicios detenidos
docker-compose start

# Reiniciar servicios
docker-compose restart

# Detener y eliminar contenedores (mantiene volúmenes)
docker-compose down

# Detener, eliminar contenedores Y volúmenes (CUIDADO: borra la BD)
docker-compose down -v
```

### Django Management

```bash
# Acceder al shell de Django
docker-compose exec web python manage.py shell

# Crear nuevo superusuario
docker-compose exec web python manage.py createsuperuser

# Ver migraciones pendientes
docker-compose exec web python manage.py showmigrations

# Acceder a la base de datos PostgreSQL
docker-compose exec db psql -U priceadmin -d price_sync_db
```

### Logs y Debugging

```bash
# Ver logs de todos los servicios
docker-compose logs

# Ver logs solo del web
docker-compose logs web

# Ver logs en tiempo real
docker-compose logs -f

# Ver últimas 100 líneas
docker-compose logs --tail=100 web
```

---

## 🔧 Solución de Problemas

### Problema: "Port 8000 already in use"

**Solución:**
```bash
# Opción 1: Detener el servicio que usa el puerto 8000
# En Windows: netstat -ano | findstr :8000
# En Mac/Linux: lsof -i :8000

# Opción 2: Cambiar el puerto en docker-compose.yml
# Cambiar "8000:8000" por "8080:8000"
```

### Problema: "Database connection failed"

**Solución:**
```bash
# Verificar que PostgreSQL está corriendo
docker-compose ps

# Reiniciar el contenedor de BD
docker-compose restart db

# Esperar 10 segundos y reintentar
sleep 10
docker-compose restart web
```

### Problema: "No module named 'sync_monitor'"

**Solución:**
```bash
# Verificar estructura de archivos
ls -la sync_monitor/

# Asegurarte de que existe __init__.py
touch sync_monitor/__init__.py

# Reconstruir contenedor
docker-compose down
docker-compose build
docker-compose up -d
```

### Problema: "Permission denied" en Linux

**Solución:**
```bash
# Dar permisos al script
chmod +x setup.sh
chmod +x manage.py

# Si aún falla, ejecutar con sudo
sudo docker-compose up -d
```

### Problema: Cambios en código no se reflejan

**Solución:**
```bash
# Reiniciar el contenedor web
docker-compose restart web

# Si aún no funciona, reconstruir
docker-compose down
docker-compose build
docker-compose up -d
```

---

## 📊 Estructura de Datos de Ejemplo

Después de ejecutar `init_db.py`, tendrás:

### Tiendas
| Código | Nombre | TPVs |
|--------|--------|------|
| BCN001 | Barcelona Centro | 3 |
| MAD001 | Madrid Sol | 2 |
| VAL001 | Valencia Puerto | 1 |

### TPVs
| Código | Tienda | Estado |
|--------|--------|--------|
| TPV-BCN-001 | BCN001 | ✅ Sincronizado |
| TPV-BCN-002 | BCN001 | ✅ Sincronizado |
| TPV-BCN-003 | BCN001 | ❌ Pendiente |
| TPV-MAD-001 | MAD001 | ✅ Sincronizado |
| TPV-MAD-002 | MAD001 | ❌ Pendiente |
| TPV-VAL-001 | VAL001 | ❌ Pendiente |

### Cambios de Precio
| Producto | Precio Anterior | Precio Nuevo | Estado |
|----------|----------------|--------------|---------|
| PROD_A001 | 1.20€ | 1.35€ | Pendiente |
| PROD_B002 | 2.50€ | 2.65€ | En Back Office |
| PROD_C003 | 6.50€ | 7.20€ | Enviado a TPVs |

---

## 🎓 Próximos Pasos

Una vez tengas el sistema funcionando:

1. **Explorar la interfaz**: Familiarízate con todas las pantallas
2. **Crear datos propios**: Añade tus propias tiendas y TPVs
3. **Probar el flujo completo**: Desde detección hasta distribución
4. **Revisar el código**: Entiende cómo funciona cada componente
5. **Personalizar**: Adapta la interfaz y lógica a tus necesidades

---

## 📞 Soporte

Si tienes problemas:

1. Revisa la sección de "Solución de Problemas"
2. Verifica los logs: `docker-compose logs -f`
3. Comprueba que todos los archivos están en su lugar
4. Asegúrate de que Docker tiene suficientes recursos asignados

---

## ✅ Checklist de Instalación

- [ ] Docker y Docker Compose instalados
- [ ] Estructura de directorios creada
- [ ] Todos los archivos copiados
- [ ] `docker-compose build` ejecutado
- [ ] `docker-compose up -d` ejecutado
- [ ] Migraciones ejecutadas
- [ ] Superusuario creado
- [ ] Datos de ejemplo cargados
- [ ] Acceso a http://localhost:8000 funciona
- [ ] Panel admin accesible

---

¡Disfruta del prototipo! 🎉