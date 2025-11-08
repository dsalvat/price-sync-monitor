from django.apps import AppConfig

class SyncMonitorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sync_monitor'
    verbose_name = 'Monitor de Sincronización'
