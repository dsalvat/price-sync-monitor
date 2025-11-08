from django.db import models
from django.utils import timezone


class Store(models.Model):
    """Representa una tienda física"""
    code = models.CharField(max_length=50, unique=True, verbose_name="Código Tienda")
    name = models.CharField(max_length=200, verbose_name="Nombre")
    address = models.TextField(blank=True, verbose_name="Dirección")
    active = models.BooleanField(default=True, verbose_name="Activa")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Tienda"
        verbose_name_plural = "Tiendas"
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_sync_status(self):
        """Devuelve el estado del semáforo: green, yellow, red"""
        tpvs = self.tpvs.filter(active=True)
        if not tpvs.exists():
            return 'red'
        
        total = tpvs.count()
        synced = tpvs.filter(is_synced=True).count()
        
        if synced == total:
            return 'green'
        elif synced > 0:
            return 'yellow'
        else:
            return 'red'


class TPV(models.Model):
    """Terminal Punto de Venta"""
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='tpvs', verbose_name="Tienda")
    code = models.CharField(max_length=50, unique=True, verbose_name="Código TPV")
    name = models.CharField(max_length=200, verbose_name="Nombre")
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name="Dirección IP")
    is_synced = models.BooleanField(default=False, verbose_name="Sincronizado")
    last_sync = models.DateTimeField(null=True, blank=True, verbose_name="Última Sincronización")
    active = models.BooleanField(default=True, verbose_name="Activo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "TPV"
        verbose_name_plural = "TPVs"
        ordering = ['store', 'code']

    def __str__(self):
        return f"{self.store.code} - {self.code}"

    def get_sync_status(self):
        """Devuelve green o red según estado de sincronización"""
        return 'green' if self.is_synced else 'red'


class PriceChange(models.Model):
    """Cambio de precio desde SAP a BigQuery"""
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('approved', 'Aprobado'),
        ('sent_to_backoffice', 'Enviado a Back Office'),
        ('sent_to_tpvs', 'Enviado a TPVs'),
        ('rejected', 'Rechazado'),
    ]

    external_id = models.CharField(max_length=100, unique=True, verbose_name="ID Externo")
    product_code = models.CharField(max_length=100, verbose_name="Código Producto")
    product_name = models.CharField(max_length=300, blank=True, verbose_name="Nombre Producto")
    old_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Anterior")
    new_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Nuevo")
    effective_date = models.DateTimeField(verbose_name="Fecha Efectiva")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Estado")
    
    detected_at = models.DateTimeField(default=timezone.now, verbose_name="Detectado")
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name="Aprobado")
    sent_to_backoffice_at = models.DateTimeField(null=True, blank=True, verbose_name="Enviado a BO")
    sent_to_tpvs_at = models.DateTimeField(null=True, blank=True, verbose_name="Enviado a TPVs")
    
    approved_by = models.CharField(max_length=100, blank=True, verbose_name="Aprobado por")
    notes = models.TextField(blank=True, verbose_name="Notas")
    
    bigquery_data = models.JSONField(blank=True, null=True, verbose_name="Datos BigQuery")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cambio de Precio"
        verbose_name_plural = "Cambios de Precio"
        ordering = ['-detected_at']

    def __str__(self):
        return f"{self.product_code} - {self.old_price} → {self.new_price}"


class SyncLog(models.Model):
    """Registro de sincronizaciones"""
    LOG_TYPE_CHOICES = [
        ('backoffice', 'Back Office'),
        ('tpv', 'TPV'),
        ('consistency_check', 'Verificación Consistencia'),
    ]

    log_type = models.CharField(max_length=20, choices=LOG_TYPE_CHOICES, verbose_name="Tipo")
    tpv = models.ForeignKey(TPV, on_delete=models.CASCADE, null=True, blank=True, related_name='sync_logs')
    price_change = models.ForeignKey(PriceChange, on_delete=models.CASCADE, null=True, blank=True, related_name='sync_logs')
    
    success = models.BooleanField(default=True, verbose_name="Exitoso")
    message = models.TextField(verbose_name="Mensaje")
    details = models.JSONField(blank=True, null=True, verbose_name="Detalles")
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Log de Sincronización"
        verbose_name_plural = "Logs de Sincronización"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.log_type} - {self.created_at}"