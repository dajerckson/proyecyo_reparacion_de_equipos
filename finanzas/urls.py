from django.urls import path
from . import views

app_name = 'finanzas'

urlpatterns = [
    path('', views.dashboard_finanzas, name='dashboard'),
    path('transacciones/', views.lista_transacciones, name='lista_transacciones'),
    path('transacciones/crear/', views.crear_transaccion, name='crear_transaccion'),
    path('transacciones/editar/<int:pk>/', views.editar_transaccion, name='editar_transaccion'),
    path('transacciones/eliminar/<int:pk>/', views.eliminar_transaccion, name='eliminar_transaccion'),
    path('facturas/', views.lista_facturas, name='lista_facturas'),
    path('facturas/crear/', views.crear_factura, name='crear_factura'),
    path('facturas/<int:pk>/', views.detalle_factura, name='detalle_factura'),
    path('alertas/', views.alertas_fiscales, name='alertas_fiscales'),
    path('alertas/crear/', views.crear_alerta_fiscal, name='crear_alerta_fiscal'),
    path('alertas/<int:pk>/completar/', views.marcar_alerta_completada, name='marcar_alerta_completada'),
    path('reportes/', views.reportes_financieros, name='reportes_financieros'),
    path('api/estadisticas/', views.api_estadisticas_financieras, name='api_estadisticas'),
]