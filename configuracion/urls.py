from django.urls import path
from . import views

urlpatterns = [
    # URLs de Usuarios
    path("usuarios/", views.users, name="usuarios"),
    path("usuarios/actualizar/<int:id>", views.updateUsers, name="actualizar_usuarios"),
    path("usuarios/deshabilitar/<int:id>", views.deleteUsers, name="deshabilitar_usuarios"),
    path("usuarios/cancelar/", views.cancelar, name="cancelar_usuarios"),
    path("usuarios/buscar/", views.buscar, name="buscar_usuario"),
    
    # URLs de Impuestos
    path("impuestos/", views.impuesto, name="impuesto"),
    path("impuestos/activar_impuesto/", views.activar_impuesto, name="activar_impuesto"),
    path("impuestos/desactivar_impuesto/", views.desactivar_impuesto, name="desactivar_impuesto"),
    path("impuestos/actualizar_impuesto/", views.actualizar_impuesto, name="actualizar_impuesto"),
    
    # URLs de Dólar
    path("dolar/", views.dolar, name="dolar"),
    path("dolar/activar_dolar/", views.activar_dolar, name="activar_dolar"),
    path("dolar/desactivar_dolar/", views.desactivar_dolar, name="desactivar_dolar"),
    path("dolar/actualizar_dolar/", views.actualizar_dolar, name="actualizar_dolar"),
    
    # URLs de Tasas de Cambio
    path("tasas/", views.tasas_cambio, name="tasas_cambio"),
    path("tasas/actualizar/", views.actualizar_tasas_manual, name="actualizar_tasas"),
    path("tasas/api/", views.obtener_tasas_actualizadas, name="api_tasas"),
    path("tasas/editar/<str:moneda>/", views.editar_tasa_manual, name="editar_tasa"),
]