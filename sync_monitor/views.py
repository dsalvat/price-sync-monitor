from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import PriceChange, Store, TPV, SyncLog
from .services import BigQueryService, CommerzziaService


def dashboard(request):
    """Dashboard principal con resumen"""
    pending_changes = PriceChange.objects.filter(status='pending').count()
    approved_changes = PriceChange.objects.filter(status='approved').count()
    stores = Store.objects.filter(active=True)
    
    stores_data = []
    for store in stores:
        stores_data.append({
            'store': store,
            'status': store.get_sync_status(),
            'tpv_count': store.tpvs.filter(active=True).count(),
            'synced_count': store.tpvs.filter(active=True, is_synced=True).count(),
        })
    
    context = {
        'pending_changes': pending_changes,
        'approved_changes': approved_changes,
        'stores_data': stores_data,
        'total_stores': stores.count(),
    }
    return render(request, 'dashboard.html', context)


def price_changes_list(request):
    """Lista de cambios de precio"""
    status_filter = request.GET.get('status', 'all')
    
    changes = PriceChange.objects.all()
    if status_filter != 'all':
        changes = changes.filter(status=status_filter)
    
    context = {
        'changes': changes[:50],  # Limitar a 50 para el prototipo
        'status_filter': status_filter,
    }
    return render(request, 'price_changes_list.html', context)


def price_change_detail(request, pk):
    """Detalle de un cambio de precio"""
    change = get_object_or_404(PriceChange, pk=pk)
    logs = change.sync_logs.all()[:20]
    
    context = {
        'change': change,
        'logs': logs,
    }
    return render(request, 'price_change_detail.html', context)


@require_http_methods(["POST"])
def approve_price_change(request, pk):
    """Aprobar cambio de precio y enviar a Back Office"""
    change = get_object_or_404(PriceChange, pk=pk)
    
    if change.status != 'pending':
        messages.error(request, 'Este cambio ya ha sido procesado.')
        return redirect('price_change_detail', pk=pk)
    
    try:
        # Enviar a Back Office
        comerzzia_service = CommerzziaService()
        result = comerzzia_service.send_price_to_backoffice(change)
        
        if result['success']:
            change.status = 'sent_to_backoffice'
            change.approved_at = timezone.now()
            change.sent_to_backoffice_at = timezone.now()
            change.approved_by = request.user.username if request.user.is_authenticated else 'admin'
            change.save()
            
            # Registrar log
            SyncLog.objects.create(
                log_type='backoffice',
                price_change=change,
                success=True,
                message='Cambio enviado correctamente a Back Office',
                details=result
            )
            
            messages.success(request, 'Cambio aprobado y enviado a Back Office correctamente.')
        else:
            messages.error(request, f'Error al enviar a Back Office: {result.get("error")}')
            
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
    
    return redirect('price_change_detail', pk=pk)


@require_http_methods(["POST"])
def send_to_tpvs(request, pk):
    """Enviar cambio a todos los TPVs"""
    change = get_object_or_404(PriceChange, pk=pk)
    
    if change.status != 'sent_to_backoffice':
        messages.error(request, 'El cambio debe estar en Back Office primero.')
        return redirect('price_change_detail', pk=pk)
    
    try:
        comerzzia_service = CommerzziaService()
        tpvs = TPV.objects.filter(active=True)
        
        success_count = 0
        error_count = 0
        
        for tpv in tpvs:
            result = comerzzia_service.send_price_to_tpv(change, tpv)
            
            if result['success']:
                tpv.is_synced = True
                tpv.last_sync = timezone.now()
                tpv.save()
                success_count += 1
                
                SyncLog.objects.create(
                    log_type='tpv',
                    tpv=tpv,
                    price_change=change,
                    success=True,
                    message=f'Sincronizado correctamente',
                    details=result
                )
            else:
                error_count += 1
                SyncLog.objects.create(
                    log_type='tpv',
                    tpv=tpv,
                    price_change=change,
                    success=False,
                    message=f'Error: {result.get("error")}',
                    details=result
                )
        
        change.status = 'sent_to_tpvs'
        change.sent_to_tpvs_at = timezone.now()
        change.save()
        
        messages.success(request, f'Enviado a {success_count} TPVs correctamente. Errores: {error_count}')
        
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
    
    return redirect('price_change_detail', pk=pk)


def stores_list(request):
    """Lista de tiendas con estado de sincronización"""
    stores = Store.objects.filter(active=True)
    
    stores_data = []
    for store in stores:
        tpvs = store.tpvs.filter(active=True)
        total = tpvs.count()
        synced = tpvs.filter(is_synced=True).count()
        
        stores_data.append({
            'store': store,
            'status': store.get_sync_status(),
            'total_tpvs': total,
            'synced_tpvs': synced,
            'pending_tpvs': total - synced,
        })
    
    context = {
        'stores_data': stores_data,
    }
    return render(request, 'stores_list.html', context)


def store_detail(request, pk):
    """Detalle de tienda con sus TPVs"""
    store = get_object_or_404(Store, pk=pk)
    tpvs = store.tpvs.filter(active=True)
    
    context = {
        'store': store,
        'tpvs': tpvs,
        'store_status': store.get_sync_status(),
    }
    return render(request, 'store_detail.html', context)


def tpv_detail(request, pk):
    """Detalle de un TPV específico"""
    tpv = get_object_or_404(TPV, pk=pk)
    logs = tpv.sync_logs.all()[:20]
    
    context = {
        'tpv': tpv,
        'logs': logs,
    }
    return render(request, 'tpv_detail.html', context)


@require_http_methods(["POST"])
def check_consistency(request):
    """Verificar consistencia entre BigQuery y Back Office"""
    try:
        bigquery_service = BigQueryService()
        comerzzia_service = CommerzziaService()
        
        # Obtener datos de BigQuery
        bq_prices = bigquery_service.get_latest_prices()
        
        # Obtener datos de Back Office
        bo_prices = comerzzia_service.get_backoffice_prices()
        
        # Comparar y registrar inconsistencias
        inconsistencies = []
        for bq_price in bq_prices:
            bo_price = next((p for p in bo_prices if p['product_code'] == bq_price['product_code']), None)
            if not bo_price or bo_price['price'] != bq_price['price']:
                inconsistencies.append({
                    'product_code': bq_price['product_code'],
                    'bigquery_price': bq_price['price'],
                    'backoffice_price': bo_price['price'] if bo_price else None,
                })
        
        SyncLog.objects.create(
            log_type='consistency_check',
            success=True,
            message=f'Verificación completada. {len(inconsistencies)} inconsistencias encontradas.',
            details={'inconsistencies': inconsistencies}
        )
        
        if inconsistencies:
            messages.warning(request, f'Se encontraron {len(inconsistencies)} inconsistencias.')
        else:
            messages.success(request, 'Todos los datos están sincronizados correctamente.')
        
    except Exception as e:
        messages.error(request, f'Error al verificar consistencia: {str(e)}')
    
    return redirect('dashboard')


def check_bigquery_updates(request):
    """Verificar si hay nuevos cambios en BigQuery"""
    try:
        bigquery_service = BigQueryService()
        new_changes = bigquery_service.check_new_price_changes()
        
        count = 0
        for change_data in new_changes:
            # Verificar si ya existe
            if not PriceChange.objects.filter(external_id=change_data['external_id']).exists():
                PriceChange.objects.create(
                    external_id=change_data['external_id'],
                    product_code=change_data['product_code'],
                    product_name=change_data.get('product_name', ''),
                    old_price=change_data['old_price'],
                    new_price=change_data['new_price'],
                    effective_date=change_data['effective_date'],
                    status='pending',
                    bigquery_data=change_data
                )
                count += 1
        
        if count > 0:
            messages.success(request, f'Se han detectado {count} nuevos cambios de precio.')
        else:
            messages.info(request, 'No hay nuevos cambios en BigQuery.')
            
    except Exception as e:
        messages.error(request, f'Error al consultar BigQuery: {str(e)}')
    
    return redirect('price_changes_list')