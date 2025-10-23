from django.urls import path
from . import views

app_name = 'calendario'

urlpatterns = [
    path('', views.calendario_view, name='calendario'),
    path('eventos/', views.obtener_eventos, name='obtener_eventos'),
    path('eventos/crear/', views.crear_evento, name='crear_evento'),
    path('eventos/<int:evento_id>/actualizar/', views.actualizar_evento, name='actualizar_evento'),
    path('eventos/<int:evento_id>/eliminar/', views.eliminar_evento, name='eliminar_evento'),
    path('verificar-hora/', views.verificar_hora_sistema, name='verificar_hora'),
]