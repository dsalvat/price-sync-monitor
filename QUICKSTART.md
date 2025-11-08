# ⚡ Quick Start - 5 Minutos

Una guía ultra-rápida para poner en marcha el sistema.

## 📦 Prerequisitos

```bash
# Verificar que tienes Docker
docker --version
docker-compose --version
```

Si no los tienes, instala [Docker Desktop](https://www.docker.com/products/docker-desktop/).

---

## 🚀 Instalación en 5 Pasos

### 1️⃣ Crea el proyecto

```bash
mkdir price-sync-monitor && cd price-sync-monitor
```

### 2️⃣ Descarga los archivos

Copia todos los archivos proporcionados siguiendo esta estructura:

```
price-sync-monitor/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── init_db.py
├── manage.py
├── Makefile
├── price_sync/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── sync_monitor/
│   ├── __init__.py
│   ├── models.py
│   ├── views.py
│   ├── services.py
│   ├── admin.py
│   └── apps.py
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── price_changes_list.html
    ├── price_change_detail.html
    ├── stores_list.html
    ├── store_detail.html
    └── tpv_detail.html
```

### 3️⃣ Instala con Make (Opción A - Recomendada)

```bash
make install
```

Cuando te lo pida, crea un superusuario:
- Username: `admin`
- Email: `admin@example.com`
- Password: `admin123` (o el que prefieras)

### 3️⃣ Instala Manualmente (Opción B)

```bash
# Construir
docker-compose build

# Levantar
docker-compose up -d

# Esperar 10 segundos
sleep 10

# Migrar base de datos
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate

# Crear admin
docker-compose exec web python manage.py createsuperuser

# Cargar datos
docker-compose exec web python init_db.py
```

### 4️⃣ Accede a la aplicación

Abre tu navegador en:

**🌐 http://localhost:8000**

### 5️⃣ ¡Explora!

Ya tienes:
- ✅ 3 Tiendas (Barcelona, Madrid, Valencia)
- ✅ 6 TPVs distribuidos
- ✅ 3 Cambios de precio de ejemplo
- ✅ Sistema de semáforos funcionando

---

## 🎯 Tutorial de 2 Minutos

### Ver el Dashboard
1. Ve a http://localhost:8000
2. Observa los **semáforos** de cada tienda:
   - 🟢 = Todo sincronizado
   - 🟡 = Parcialmente sincronizado
   - 🔴 = Sin sincronizar

### Gestionar un Cambio de Precio

**📥 1. Detectar cambios:**
```
Dashboard → "Cambios de Precio" → "🔍 Verificar Nuevos Cambios"
```

**✅ 2. Aprobar y enviar al Back Office:**
```
Click en un cambio "Pendiente" → "✓ Aprobar y Enviar a Back Office"
```

**📡 3. Distribuir a TPVs:**
```
Mismo cambio → "📡 Enviar a Todos los TPVs"
```

### Ver Estado de Tiendas

**📍 Ver todas las tiendas:**
```
Dashboard → "Tiendas"
```

**🔍 Ver TPVs de una tienda:**
```
Click en "Ver TPVs" de cualquier tienda
```

**📊 Ver detalle de un TPV:**
```
Click en "Ver Detalle" de cualquier TPV
→ Verás su historial de sincronización
```

---

## 🛠️ Comandos Esenciales

Si instalaste el **Makefile**:

```bash
make up              # Levantar servicios
make down            # Detener servicios
make logs            # Ver logs
make restart         # Reiniciar
make shell           # Shell Django
```

Sin Makefile:

```bash
docker-compose up -d        # Levantar
docker-compose down         # Detener
docker-compose logs -f      # Ver logs
docker-compose restart      # Reiniciar
```

---

## 📱 Accesos Rápidos

| Recurso | URL |
|---------|-----|
| **Dashboard** | http://localhost:8000 |
| **Cambios de Precio** | http://localhost:8000/price-changes/ |
| **Tiendas** | http://localhost:8000/stores/ |
| **Admin Django** | http://localhost:8000/admin |

**Credenciales Admin:**
- Usuario: `admin` (o el que creaste)
- Password: `admin123` (o el que creaste)

---

## 🎨 Características del Sistema

### Sistema de Semáforos

**A nivel de Tienda:**
- 🟢 **Verde**: Todos los TPVs sincronizados
- 🟡 **Amarillo**: Algunos TPVs pendientes
- 🔴 **Rojo**: Ningún TPV sincronizado

**A nivel de TPV:**
- 🟢 **Verde**: TPV sincronizado
- 🔴 **Rojo**: TPV sin sincronizar

### Flujo de Datos

```
SAP → BigQuery → Sistema → Back Office → TPVs
         ↓          ↓            ↓          ↓
    Detección  Aprobación   Central   Tiendas
```

### Estados de Cambios de Precio

- 🟡 **Pendiente**: Esperando aprobación
- 🔵 **En Back Office**: Aprobado y en central
- 🟢 **Enviado a TPVs**: Distribuido completamente

---

## 🔍 Explorar el Código

### Modelos Principales

```python
# sync_monitor/models.py

Store      # Tiendas físicas
TPV        # Terminales punto de venta
PriceChange # Cambios de precio
SyncLog    # Registro de operaciones
```

### Vistas Principales

```python
# sync_monitor/views.py

dashboard()              # Panel principal
price_changes_list()     # Lista de cambios
stores_list()            # Lista de tiendas
approve_price_change()   # Aprobar cambio
send_to_tpvs()          # Distribuir a TPVs
```

### Servicios Externos

```python
# sync_monitor/services.py

BigQueryService       # Integración BigQuery
CommerzziaService     # Integración Comerzzia
```

---

## 🎓 Siguientes Pasos

Una vez familiarizado con el sistema:

1. **Crea tus propios datos**
   - Ve al Admin: http://localhost:8000/admin
   - Añade nuevas tiendas y TPVs

2. **Prueba el flujo completo**
   - Verifica cambios → Aprueba → Distribuye
   - Observa cómo cambian los semáforos

3. **Personaliza el código**
   - Modifica `services.py` para integraciones reales
   - Ajusta las plantillas HTML a tu diseño
   - Añade validaciones adicionales

4. **Explora funciones avanzadas**
   - Verificación de consistencia
   - Logs de sincronización
   - Sistema de permisos

---

## 🆘 Ayuda Rápida

### ¿No funciona?

```bash
# Ver qué pasa
docker-compose logs -f

# Reiniciar todo
docker-compose restart

# Reset completo (¡borra datos!)
docker-compose down -v
make install
```

### Puertos ocupados

Si el puerto 8000 está en uso:

```yaml
# En docker-compose.yml, cambia:
ports:
  - "8080:8000"  # Usa 8080 en lugar de 8000
```

### Base de datos no conecta

```bash
# Reinicia PostgreSQL
docker-compose restart db
sleep 10
docker-compose restart web
```

---

## 📚 Documentación Completa

Para más detalles, consulta:
- **README.md** - Documentación técnica completa
- **GUIA_INSTALACION.md** - Guía detallada paso a paso

---

## ✨ ¡Listo!

Ya tienes un sistema funcional de sincronización de precios con:

✅ **Detección automática** de cambios desde BigQuery  
✅ **Flujo de aprobación** para administradores  
✅ **Distribución controlada** a Back Office y TPVs  
✅ **Monitorización visual** con sistema de semáforos  
✅ **Verificación de consistencia** entre sistemas  
✅ **Logs completos** de todas las operaciones  

---

**¿Tienes 5 minutos más?** Prueba a:
- Crear una tienda nueva desde el Admin
- Simular un cambio de precio completo
- Ver cómo los semáforos cambian de estado

**¡Disfruta del prototipo!** 🎉