from django.contrib import admin
from .models import Transaccion, FacturaFinanzas, ItemFacturaFinanzas, AlertaFiscal, ReporteRentabilidad

@admin.register(Transaccion)
class TransaccionAdmin(admin.ModelAdmin):
    list_display = ['descripcion', 'tipo', 'categoria', 'monto', 'fecha', 'estado', 'creado_por']
    list_filter = ['tipo', 'categoria', 'estado', 'fecha']
    search_fields = ['descripcion', 'creado_por__username']
    date_hierarchy = 'fecha'
    readonly_fields = ['creado_en']

@admin.register(FacturaFinanzas)
class FacturaAdmin(admin.ModelAdmin):
    list_display = ['numero_factura', 'cliente_nombre', 'fecha_emision', 'fecha_vencimiento', 'total', 'estado']
    list_filter = ['estado', 'fecha_emision', 'fecha_vencimiento']
    search_fields = ['numero_factura', 'cliente_nombre']
    readonly_fields = ['fecha_emision']

@admin.register(AlertaFiscal)
class AlertaFiscalAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'tipo', 'fecha_recordatorio', 'fecha_vencimiento', 'completada', 'creado_por']
    list_filter = ['tipo', 'completada', 'fecha_vencimiento']
    search_fields = ['titulo', 'descripcion']
    readonly_fields = ['creado_en']

@admin.register(ReporteRentabilidad)
class ReporteRentabilidadAdmin(admin.ModelAdmin):
    list_display = ['periodo', 'fecha_inicio', 'fecha_fin', 'ingresos_totales', 'ganancia_neta', 'margen_ganancia']
    list_filter = ['periodo']
    readonly_fields = ['ingresos_totales', 'costos_totales', 'ganancia_neta', 'margen_ganancia', 'generado_en']

@admin.register(ItemFacturaFinanzas)
class ItemFacturaAdmin(admin.ModelAdmin):
    list_display = ['factura', 'descripcion', 'cantidad', 'precio_unitario', 'total']
    list_filter = ['factura']
    search_fields = ['descripcion', 'factura__numero_factura']