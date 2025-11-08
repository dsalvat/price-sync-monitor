from django.contrib import admin
from django.urls import path
from sync_monitor import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Cambios de precio
    path('price-changes/', views.price_changes_list, name='price_changes_list'),
    path('price-changes/<int:pk>/', views.price_change_detail, name='price_change_detail'),
    path('price-changes/<int:pk>/approve/', views.approve_price_change, name='approve_price_change'),
    path('price-changes/<int:pk>/send-to-tpvs/', views.send_to_tpvs, name='send_to_tpvs'),
    path('price-changes/check-updates/', views.check_bigquery_updates, name='check_bigquery_updates'),
    
    # Tiendas y TPVs
    path('stores/', views.stores_list, name='stores_list'),
    path('stores/<int:pk>/', views.store_detail, name='store_detail'),
    path('tpvs/<int:pk>/', views.tpv_detail, name='tpv_detail'),
    
    # Verificación de consistencia
    path('check-consistency/', views.check_consistency, name='check_consistency'),
]