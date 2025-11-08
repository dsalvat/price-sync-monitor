from django.contrib import admin
from .models import Store, TPV, PriceChange, SyncLog


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'active', 'get_tpv_count', 'get_sync_status']
    list_filter = ['active']
    search_fields = ['code', 'name']
    
    def get_tpv_count(self, obj):
        return obj.tpvs.filter(active=True).count()
    get_tpv_count.short_description = 'TPVs Activos'
    
    def get_sync_status(self, obj):
        status = obj.get_sync_status()
        colors = {'green': '🟢', 'yellow': '🟡', 'red': '🔴'}
        return colors.get(status, '⚫')
    get_sync_status.short_description = 'Estado'


@admin.register(TPV)
class TPVAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'store', 'ip_address', 'is_synced', 'last_sync', 'active']
    list_filter = ['active', 'is_synced', 'store']
    search_fields = ['code', 'name', 'ip_address']
    list_select_related = ['store']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('store', 'code', 'name')
        }),
        ('Configuración Técnica', {
            'fields': ('ip_address', 'active')
        }),
        ('Estado de Sincronización', {
            'fields': ('is_synced', 'last_sync'),
            'classes': ('collapse',)
        }),
    )


@admin.register(PriceChange)
class PriceChangeAdmin(admin.ModelAdmin):
    list_display = ['id', 'product_code', 'product_name', 'old_price', 'new_price', 'status', 'detected_at']
    list_filter = ['status', 'detected_at']
    search_fields = ['product_code', 'product_name', 'external_id']
    date_hierarchy = 'detected_at'
    
    fieldsets = (
        ('Información del Producto', {
            'fields': ('external_id', 'product_code', 'product_name')
        }),
        ('Cambio de Precio', {
            'fields': ('old_price', 'new_price', 'effective_date')
        }),
        ('Estado y Aprobación', {
            'fields': ('status', 'approved_by', 'notes')
        }),
        ('Fechas', {
            'fields': ('detected_at', 'approved_at', 'sent_to_backoffice_at', 'sent_to_tpvs_at'),
            'classes': ('collapse',)
        }),
        ('Datos Adicionales', {
            'fields': ('bigquery_data',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['detected_at', 'created_at', 'updated_at']


@admin.register(SyncLog)
class SyncLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'log_type', 'tpv', 'success', 'message', 'created_at']
    list_filter = ['log_type', 'success', 'created_at']
    search_fields = ['message', 'tpv__code']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']
    
    def has_add_permission(self, request):
        return False  # Los logs se crean automáticamente