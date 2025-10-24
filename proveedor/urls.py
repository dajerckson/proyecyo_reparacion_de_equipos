from django.urls import path
from . import views

urlpatterns = [
    path('registrar_proveedor/', views.registrar_proveedor, name='registrar_proveedor'),
    path('listar_proveedores/', views.listar_proveedores, name='listar_proveedores'),
    path('editar_proveedor/<int:proveedor_id>/', views.editar_proveedor, name='editar_proveedor'),
    path('eliminar_proveedor/<int:proveedor_id>/', views.eliminar_proveedor, name='eliminar_proveedor'),
]