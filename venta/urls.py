from django.urls import path
from . import views

urlpatterns = [
    path("cliente/", views.client, name="cliente"),
    path("cliente/cancelar/", views.cancelar, name="cancelar"),
    path("facturar_cliente/", views.facturar_cliente, name="facturar_cliente"),
    path("facturar_cliente/agregar/<int:id>", views.agregar, name="agregar"),
    path("facturar_cliente/eliminar/<int:id>", views.eliminar, name="eliminar"),
    path("facturar_cliente/editar/<int:id>", views.editar, name="editar"),
    path("facturar_cliente/cancelar_editar/", views.cancelar_editar, name="cancelar_editar"),
    path("facturar_cliente/cancelar_facturar/", views.cancelar_facturar, name="cancelar_facturar"),
    path("facturar_cliente/facturar/", views.facturar, name="facturar"),
    path("facturar_cliente/recibo/<int:id>", views.recibo, name="recibo"),
    
    path("cambiar_moneda/", views.cambiar_moneda, name="cambiar_moneda"),
    path("actualizar_tasas_venta/", views.actualizar_tasas_venta, name="actualizar_tasas_venta"),
]