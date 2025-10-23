from django.urls import path
from . import views

urlpatterns = [
    path('consultar_inventario/', views.consultar_inventario, name='consultar_inventario'),
    path('consultar_reparacion/', views.consultar_reparacion, name='consultar_reparacion'),
    path('consultar_cliente/', views.consultar_cliente, name='consultar_cliente'),
    path('consultar_venta/', views.consultar_venta, name='consultar_venta'),
    path('consultar_dashboard/', views.consultar_dashboard, name='consultar_dashboard'),
    path('inventario_detalle/', views.inventario_detalle, name='inventario_detalle'),
]