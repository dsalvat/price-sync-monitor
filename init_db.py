"""
Script para inicializar la base de datos con datos de ejemplo
Ejecutar con: docker-compose exec web python init_db.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'price_sync.settings')
django.setup()

from sync_monitor.models import Store, TPV, PriceChange
from django.utils import timezone
from decimal import Decimal


def create_sample_data():
    print("Creando datos de ejemplo...")
    
    # Crear tiendas
    stores_data = [
        {'code': 'BCN001', 'name': 'Tienda Barcelona Centro', 'address': 'Paseo de Gracia, 123, Barcelona'},
        {'code': 'MAD001', 'name': 'Tienda Madrid Sol', 'address': 'Gran Vía, 45, Madrid'},
        {'code': 'VAL001', 'name': 'Tienda Valencia Puerto', 'address': 'Avenida del Puerto, 67, Valencia'},
    ]
    
    stores = []
    for store_data in stores_data:
        store, created = Store.objects.get_or_create(
            code=store_data['code'],
            defaults={
                'name': store_data['name'],
                'address': store_data['address'],
                'active': True
            }
        )
        stores.append(store)
        status = "creada" if created else "ya existía"
        print(f"  Tienda {store.code}: {status}")
    
    # Crear TPVs
    tpvs_data = [
        # Barcelona
        {'store_code': 'BCN001', 'code': 'TPV-BCN-001', 'name': 'Caja Principal', 'ip': '192.168.1.101', 'synced': True},
        {'store_code': 'BCN001', 'code': 'TPV-BCN-002', 'name': 'Caja Secundaria', 'ip': '192.168.1.102', 'synced': True},
        {'store_code': 'BCN001', 'code': 'TPV-BCN-003', 'name': 'Caja Rápida', 'ip': '192.168.1.103', 'synced': False},
        
        # Madrid
        {'store_code': 'MAD001', 'code': 'TPV-MAD-001', 'name': 'Caja Principal', 'ip': '192.168.2.101', 'synced': True},
        {'store_code': 'MAD001', 'code': 'TPV-MAD-002', 'name': 'Caja Secundaria', 'ip': '192.168.2.102', 'synced': False},
        
        # Valencia
        {'store_code': 'VAL001', 'code': 'TPV-VAL-001', 'name': 'Caja Principal', 'ip': '192.168.3.101', 'synced': False},
    ]
    
    for tpv_data in tpvs_data:
        store = Store.objects.get(code=tpv_data['store_code'])
        tpv, created = TPV.objects.get_or_create(
            code=tpv_data['code'],
            defaults={
                'store': store,
                'name': tpv_data['name'],
                'ip_address': tpv_data['ip'],
                'is_synced': tpv_data['synced'],
                'last_sync': timezone.now() if tpv_data['synced'] else None,
                'active': True
            }
        )
        status = "creado" if created else "ya existía"
        print(f"  TPV {tpv.code}: {status}")
    
    # Crear cambios de precio de ejemplo
    price_changes_data = [
        {
            'external_id': 'SAP_2024_001',
            'product_code': 'PROD_A001',
            'product_name': 'Leche Entera 1L',
            'old_price': Decimal('1.20'),
            'new_price': Decimal('1.35'),
            'status': 'pending'
        },
        {
            'external_id': 'SAP_2024_002',
            'product_code': 'PROD_B002',
            'product_name': 'Pan Integral 500g',
            'old_price': Decimal('2.50'),
            'new_price': Decimal('2.65'),
            'status': 'sent_to_backoffice'
        },
        {
            'external_id': 'SAP_2024_003',
            'product_code': 'PROD_C003',
            'product_name': 'Aceite de Oliva 1L',
            'old_price': Decimal('6.50'),
            'new_price': Decimal('7.20'),
            'status': 'sent_to_tpvs'
        },
    ]
    
    for change_data in price_changes_data:
        change, created = PriceChange.objects.get_or_create(
            external_id=change_data['external_id'],
            defaults={
                'product_code': change_data['product_code'],
                'product_name': change_data['product_name'],
                'old_price': change_data['old_price'],
                'new_price': change_data['new_price'],
                'effective_date': timezone.now(),
                'status': change_data['status'],
                'detected_at': timezone.now()
            }
        )
        status = "creado" if created else "ya existía"
        print(f"  Cambio {change.product_code}: {status}")
    
    print("\n✓ Inicialización completada!")
    print(f"  Tiendas: {Store.objects.count()}")
    print(f"  TPVs: {TPV.objects.count()}")
    print(f"  Cambios de precio: {PriceChange.objects.count()}")
    print("\nAccede al sistema en: http://localhost:8000")


if __name__ == '__main__':
    create_sample_data()