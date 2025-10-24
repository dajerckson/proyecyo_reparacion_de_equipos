from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Transaccion(models.Model):
    TIPO_CHOICES = [
        ('INGRESO', 'Ingreso'),
        ('EGRESO', 'Egreso'),
    ]
    
    CATEGORIA_CHOICES = [
        ('VENTA', 'Venta de dispositivo'),
        ('REPARACION', 'Servicio de reparación'),
        ('REPUESTO', 'Venta de repuesto'),
        ('COMPRA', 'Compra de inventario'),
        ('GASTO', 'Gasto operativo'),
        ('SALARIO', 'Salarios'),
        ('IMPUESTO', 'Impuestos'),
        ('OTRO', 'Otro'),
    ]
    
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('COMPLETADO', 'Completado'),
        ('CANCELADO', 'Cancelado'),
    ]
    
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    categoria = models.CharField(max_length=20, choices=CATEGORIA_CHOICES)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    descripcion = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    fecha_vencimiento = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='COMPLETADO')
    
    # Campos para facturación
    impuesto = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Campos para relacionar con otros módulos (opcionales)
    referencia_venta = models.CharField(max_length=100, blank=True, null=True)
    referencia_reparacion = models.CharField(max_length=100, blank=True, null=True)
    cliente_nombre = models.CharField(max_length=200, blank=True, null=True)
    
    creado_por = models.ForeignKey(User, on_delete=models.CASCADE)
    creado_en = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-fecha']
        verbose_name_plural = "Transacciones"
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.descripcion} - ${self.monto}"
    
    def save(self, *args, **kwargs):
        if not self.subtotal and self.monto:
            self.subtotal = self.monto - self.impuesto
        super().save(*args, **kwargs)

class FacturaFinanzas(models.Model):
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADA', 'Pagada'),
        ('VENCIDA', 'Vencida'),
        ('CANCELADA', 'Cancelada'),
    ]
    
    numero_factura = models.CharField(max_length=20, unique=True)
    cliente_nombre = models.CharField(max_length=200)
    fecha_emision = models.DateField(auto_now_add=True)
    fecha_vencimiento = models.DateField()
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default='PENDIENTE')
    
    # Totales
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    impuesto = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Referencia a venta original (opcional)
    referencia_venta = models.CharField(max_length=100, blank=True, null=True)
    
    # Datos de envío
    enviada = models.BooleanField(default=False)
    fecha_envio = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-fecha_emision']
        verbose_name_plural = "Facturas Finanzas"
    
    def __str__(self):
        return f"Factura {self.numero_factura} - {self.cliente_nombre}"
    
    def save(self, *args, **kwargs):
        if not self.total and self.subtotal:
            self.total = self.subtotal + self.impuesto
        super().save(*args, **kwargs)

class ItemFacturaFinanzas(models.Model):
    factura = models.ForeignKey(FacturaFinanzas, on_delete=models.CASCADE, related_name='items')
    descripcion = models.CharField(max_length=200)
    cantidad = models.IntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    impuesto = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    def save(self, *args, **kwargs):
        self.total = (self.cantidad * self.precio_unitario) + self.impuesto
        super().save(*args, **kwargs)

class AlertaFiscal(models.Model):
    TIPO_CHOICES = [
        ('IMPUESTO', 'Pago de impuestos'),
        ('BALANCE', 'Presentación de balance'),
        ('DECLARACION', 'Declaración jurada'),
        ('OTRO', 'Otro'),
    ]
    
    titulo = models.CharField(max_length=200)
    tipo = models.CharField(max_length=15, choices=TIPO_CHOICES)
    descripcion = models.TextField()
    fecha_recordatorio = models.DateField()
    fecha_vencimiento = models.DateField()
    completada = models.BooleanField(default=False)
    
    creado_por = models.ForeignKey(User, on_delete=models.CASCADE)
    creado_en = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['fecha_vencimiento']
    
    def __str__(self):
        return f"{self.titulo} - Vence: {self.fecha_vencimiento}"

class ReporteRentabilidad(models.Model):
    PERIODO_CHOICES = [
        ('DIARIO', 'Diario'),
        ('SEMANAL', 'Semanal'),
        ('MENSUAL', 'Mensual'),
        ('ANUAL', 'Anual'),
    ]
    
    periodo = models.CharField(max_length=10, choices=PERIODO_CHOICES)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    
    # Métricas financieras
    ingresos_totales = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    costos_totales = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    ganancia_neta = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    margen_ganancia = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Rentabilidad por categoría
    rentabilidad_categorias = models.JSONField(default=dict)
    
    generado_en = models.DateTimeField(auto_now_add=True)
    generado_por = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['-fecha_inicio']
    
    def save(self, *args, **kwargs):
        if self.ingresos_totales > 0:
            self.margen_ganancia = ((self.ingresos_totales - self.costos_totales) / self.ingresos_totales) * 100
        self.ganancia_neta = self.ingresos_totales - self.costos_totales
        super().save(*args, **kwargs)