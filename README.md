# Sistema de Sincronización de Precios SAP → BigQuery → Comerzzia

Prototipo de aplicación web Django para controlar y monitorizar el flujo de datos de cambios de precio desde SAP a BigQuery, y su posterior distribución al sistema Comerzzia (Back Office y TPVs).

## 🎯 Características

- **Monitorización de cambios de precio**: Detecta nuevos cambios desde BigQuery
- **Flujo de aprobación**: El administrador aprueba cambios antes de enviarlos
- **Gestión de distribución**: Control de envío a Back Office y TPVs
- **Sistema de semáforos**: Visualización del estado de sincronización
  - 🟢 Verde: Todos los TPVs sincronizados
  - 🟡 Amarillo: Sincronización parcial
  - 🔴 Rojo: Sin sincronizar
- **Verificación de consistencia**: Compara datos entre BigQuery y Back Office
- **Logs de sincronización**: Registro detallado de todas las operaciones

## 📋 Estructura del Proyecto

```
price-sync-monitor/
├── docker-compose.yml          # Configuración de Docker
├── Dockerfile                  # Imagen Docker
├── requirements.txt            # Dependencias Python
├── init_db.py                  # Script de datos de ejemplo
├── README.md                   # Este archivo
├── price_sync/                 # Configuración Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── sync_monitor/               # Aplicación principal
│   ├── models.py              # Modelos de datos
│   ├── views.py               # Vistas y lógica
│   ├── services.py            # Servicios externos (BigQuery, Comerzzia)
│   └── admin.py               # Administración Django
└── templates/                  # Plantillas HTML
    ├── base.html
    ├── dashboard.html
    ├── price_changes_list.html
    ├── price_change_detail.html
    ├── stores_list.html
    ├── store_detail.html
    └── tpv_detail.html
```

## 🚀 Instalación y Puesta en Marcha

### Requisitos Previos

- Docker
- Docker Compose

### Paso 1: Crear la estructura del proyecto

```bash
# Crear directorio principal
mkdir price-sync-monitor
cd price-sync-monitor

# Crear estructura de directorios
mkdir -p price_sync sync_monitor templates static
```

### Paso 2: Copiar los archivos

Copia todos los archivos proporcionados en sus respectivas ubicaciones según la estructura anterior.

### Paso 3: Crear archivos adicionales necesarios

```bash
# Crear __init__.py en price_sync
touch price_sync/__init__.py

# Crear __init__.py y otros archivos en sync_monitor
touch sync_monitor/__init__.py
touch sync_monitor/apps.py
```

**Contenido de `sync_monitor/apps.py`:**
```python
from django.apps import AppConfig

class SyncMonitorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sync_monitor'
    verbose_name = 'Monitor de Sincronización'
```

**Contenido de `price_sync/wsgi.py`:**
```python
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'price_sync.settings')
application = get_wsgi_application()
```

### Paso 4: Levantar los contenedores

```bash
# Construir las imágenes
docker-compose build

# Levantar los servicios
docker-compose up -d
```

### Paso 5: Configurar la base de datos

```bash
# Ejecutar migraciones
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate

# Crear superusuario para el admin
docker-compose exec web python manage.py createsuperuser
```

### Paso 6: Cargar datos de ejemplo

```bash
docker-compose exec web python init_db.py
```

### Paso 7: Acceder a la aplicación

- **Aplicación principal**: http://localhost:8000
- **Panel de administración**: http://localhost:8000/admin

## 📖 Guía de Uso

### Dashboard Principal

El dashboard muestra:
- Resumen de cambios pendientes y aprobados
- Estado de todas las tiendas con semáforos
- Acceso rápido a funciones principales

### Flujo de Trabajo de Cambios de Precio

1. **Detección**: Click en "Verificar Nuevos Cambios BigQuery"
2. **Aprobación**: Revisar cambio → "Aprobar y Enviar a Back Office"
3. **Distribución**: Una vez en Back Office → "Enviar a Todos los TPVs"

### Monitorización de Tiendas

- Vista de todas las tiendas con estado de sincronización
- Detalle de cada tienda con sus TPVs
- Detalle individual de cada TPV con historial

### Sistema de Semáforos

**A nivel de Tienda:**
- 🟢 Verde: Todos los TPVs sincronizados
- 🟡 Amarillo: Algunos TPVs pendientes
- 🔴 Rojo: Ningún TPV sincronizado

**A nivel de TPV:**
- 🟢 Verde: TPV sincronizado
- 🔴 Rojo: TPV pendiente

## 🔧 Configuración

### Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
# Base de datos
DB_NAME=price_sync_db
DB_USER=priceadmin
DB_PASSWORD=priceadmin123
DB_HOST=db
DB_PORT=5432

# Django
SECRET_KEY=tu-secret-key-aqui
DEBUG=True

# BigQuery (cuando se implemente)
BIGQUERY_PROJECT_ID=your-project-id
BIGQUERY_DATASET=price_changes
BIGQUERY_TABLE=sap_prices

# Comerzzia (cuando se implemente)
COMERZZIA_BACKOFFICE_URL=http://backoffice.local:8080
COMERZZIA_API_KEY=your-api-key
```

## 📊 Modelos de Datos

### Store (Tienda)
- Código, nombre, dirección
- Estado activo/inactivo
- Método para calcular estado de sincronización

### TPV (Terminal Punto de Venta)
- Asociado a una tienda
- Código, nombre, IP
- Estado de sincronización
- Última sincronización

### PriceChange (Cambio de Precio)
- Información del producto
- Precio anterior y nuevo
- Estados: pending, sent_to_backoffice, sent_to_tpvs
- Fechas de detección, aprobación y envíos

### SyncLog (Log de Sincronización)
- Registro de todas las operaciones
- Tipo: backoffice, tpv, consistency_check
- Éxito/Error con detalles

## 🔌 Integraciones Externas

El prototipo incluye servicios mock para:

### BigQueryService
- `check_new_price_changes()`: Detecta nuevos cambios
- `get_latest_prices()`: Obtiene precios actuales

### CommerzziaService
- `send_price_to_backoffice()`: Envía cambio al Back Office
- `send_price_to_tpv()`: Envía cambio a un TPV específico
- `get_backoffice_prices()`: Obtiene precios del Back Office

**Nota**: Para producción, implementar las llamadas reales a las APIs correspondientes en `sync_monitor/services.py`.

## 🛠️ Comandos Útiles

```bash
# Ver logs
docker-compose logs -f web

# Acceder al shell de Django
docker-compose exec web python manage.py shell

# Crear migraciones
docker-compose exec web python manage.py makemigrations

# Aplicar migraciones
docker-compose exec web python manage.py migrate

# Detener servicios
docker-compose down

# Detener y eliminar volúmenes
docker-compose down -v
```

## 🎨 Personalización

### Añadir nuevas tiendas y TPVs

Usa el panel de administración Django o el shell:

```python
from sync_monitor.models import Store, TPV

# Crear tienda
store = Store.objects.create(
    code='SEV001',
    name='Tienda Sevilla Centro',
    address='Calle Sierpes, 45',
    active=True
)

# Crear TPV
tpv = TPV.objects.create(
    store=store,
    code='TPV-SEV-001',
    name='Caja Principal',
    ip_address='192.168.4.101',
    active=True
)
```

## 🔐 Seguridad

Para producción:
- Cambiar SECRET_KEY
- Establecer DEBUG=False
- Configurar ALLOWED_HOSTS
- Usar HTTPS
- Implementar autenticación robusta
- Validar permisos de usuario

## 📝 Notas de Desarrollo

- Este es un prototipo funcional
- Los servicios de BigQuery y Comerzzia usan datos mock
- En producción, implementar las integraciones reales
- Añadir tests unitarios e integración
- Implementar sistema de notificaciones
- Añadir validaciones adicionales

## 🤝 Contribuir

Para mejorar el prototipo:
1. Implementar integraciones reales con BigQuery
2. Añadir autenticación y autorización
3. Implementar notificaciones en tiempo real
4. Añadir dashboard con gráficos
5. Implementar sistema de rollback

## 📄 Licencia

Proyecto de prototipo interno.

---

**¿Necesitas ayuda?** Revisa los logs con `docker-compose logs -f` o accede al shell de Django para depuración.