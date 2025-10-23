from django.contrib import admin
from .models import Evento

@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'fecha_inicio', 'fecha_fin', 'recurrencia', 'usuario']
    list_filter = ['recurrencia', 'fecha_inicio', 'fecha_creacion']
    search_fields = ['nombre', 'descripcion', 'comentarios']
    date_hierarchy = 'fecha_inicio'
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'descripcion', 'usuario')
        }),
        ('Fechas', {
            'fields': ('fecha_inicio', 'fecha_fin', 'recurrencia', 'fecha_recurrencia_fin')
        }),
        ('Contenido Adicional', {
            'fields': ('imagen', 'comentarios')
        }),
        ('Metadatos', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )