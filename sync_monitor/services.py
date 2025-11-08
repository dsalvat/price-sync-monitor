"""
Servicios para integración con BigQuery y Comerzzia
"""
from django.conf import settings
from datetime import datetime, timedelta
import requests


class BigQueryService:
    """Servicio para interactuar con BigQuery"""
    
    def __init__(self):
        self.project_id = settings.BIGQUERY_PROJECT_ID
        self.dataset = settings.BIGQUERY_DATASET
        self.table = settings.BIGQUERY_TABLE
    
    def check_new_price_changes(self):
        """
        Consulta BigQuery para detectar nuevos cambios de precio
        En producción, aquí iría la integración real con BigQuery
        """
        # MOCK para el prototipo
        # En producción: 
        # from google.cloud import bigquery
        # client = bigquery.Client(project=self.project_id)
        # query = f"""
        #     SELECT * FROM `{self.project_id}.{self.dataset}.{self.table}`
        #     WHERE timestamp > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
        # """
        # results = client.query(query).result()
        
        # Datos de ejemplo para el prototipo
        mock_data = [
            {
                'external_id': f'SAP_{datetime.now().timestamp()}',
                'product_code': 'PROD001',
                'product_name': 'Producto Ejemplo 1',
                'old_price': 10.50,
                'new_price': 12.00,
                'effective_date': datetime.now(),
            }
        ]
        
        return mock_data
    
    def get_latest_prices(self):
        """Obtiene los últimos precios de BigQuery"""
        # MOCK para el prototipo
        mock_prices = [
            {'product_code': 'PROD001', 'price': 12.00, 'updated_at': datetime.now()},
            {'product_code': 'PROD002', 'price': 25.50, 'updated_at': datetime.now()},
            {'product_code': 'PROD003', 'price': 8.75, 'updated_at': datetime.now()},
        ]
        return mock_prices


class CommerzziaService:
    """Servicio para interactuar con Comerzzia Back Office y TPVs"""
    
    def __init__(self):
        self.backoffice_url = settings.COMERZZIA_BACKOFFICE_URL
        self.api_key = settings.COMERZZIA_API_KEY
    
    def send_price_to_backoffice(self, price_change):
        """
        Envía un cambio de precio al Back Office de Comerzzia
        """
        # MOCK para el prototipo
        # En producción:
        # payload = {
        #     'product_code': price_change.product_code,
        #     'new_price': float(price_change.new_price),
        #     'effective_date': price_change.effective_date.isoformat(),
        # }
        # 
        # response = requests.post(
        #     f'{self.backoffice_url}/api/prices/update',
        #     json=payload,
        #     headers={'Authorization': f'Bearer {self.api_key}'},
        #     timeout=30
        # )
        # 
        # if response.status_code == 200:
        #     return {'success': True, 'data': response.json()}
        # else:
        #     return {'success': False, 'error': response.text}
        
        # Simulación para el prototipo
        return {
            'success': True,
            'message': 'Precio actualizado en Back Office',
            'timestamp': datetime.now().isoformat()
        }
    
    def send_price_to_tpv(self, price_change, tpv):
        """
        Envía un cambio de precio a un TPV específico
        """
        # MOCK para el prototipo
        # En producción, esto podría ser una llamada a la API del TPV
        # o enviar un comando a través del Back Office
        
        # Simulación de éxito/fallo aleatorio para testing
        import random
        success = random.random() > 0.1  # 90% de éxito
        
        if success:
            return {
                'success': True,
                'message': f'Precio sincronizado en TPV {tpv.code}',
                'timestamp': datetime.now().isoformat()
            }
        else:
            return {
                'success': False,
                'error': 'Error de comunicación con el TPV'
            }
    
    def get_backoffice_prices(self):
        """Obtiene los precios actuales del Back Office"""
        # MOCK para el prototipo
        mock_prices = [
            {'product_code': 'PROD001', 'price': 12.00, 'updated_at': datetime.now()},
            {'product_code': 'PROD002', 'price': 25.50, 'updated_at': datetime.now()},
            {'product_code': 'PROD003', 'price': 8.75, 'updated_at': datetime.now()},
        ]
        return mock_prices
    
    def check_tpv_connectivity(self, tpv):
        """Verifica la conectividad con un TPV"""
        # MOCK para el prototipo
        import random
        return random.random() > 0.2  # 80% disponible