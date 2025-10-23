from django.db import models
from django.utils import timezone
import datetime

class Impuesto(models.Model):
    iva = models.CharField(max_length=50)
    valor = models.DecimalField(max_digits=5, decimal_places=2)
    is_active = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Impuesto'
        verbose_name_plural = 'Impuestos'
    
    def __str__(self):
        return f"{self.iva} - {self.valor}%"

class Dolar(models.Model):
    moneda = models.CharField(max_length=50)
    valor = models.DecimalField(max_digits=10, decimal_places=4)
    is_active = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Configuración Dólar'
        verbose_name_plural = 'Configuraciones Dólar'
    
    def __str__(self):
        return f"{self.moneda} - {self.valor}"

class TasaCambio(models.Model):
    MONEDA_CHOICES = [
        ('EUR', 'Euro'),
        ('CNY', 'Yuan Chino'),
        ('TRY', 'Lira Turca'),
        ('RUB', 'Rublo Ruso'),
        ('USD', 'Dólar Estadounidense'),
        ('PETRO', 'PETRO'),
    ]
    
    moneda = models.CharField(max_length=10, choices=MONEDA_CHOICES, unique=True)
    valor = models.DecimalField(max_digits=15, decimal_places=8, default=0)
    valor_anterior = models.DecimalField(max_digits=15, decimal_places=8, default=0)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    icono = models.CharField(max_length=50, default='fas fa-money-bill-wave')
    ultima_actualizacion_automatica = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Tasa de Cambio'
        verbose_name_plural = 'Tasas de Cambio'
        ordering = ['moneda']
    
    def __str__(self):
        return f"{self.get_moneda_display()}: {self.valor}"
    
    @property
    def variacion(self):
        if self.valor_anterior and self.valor_anterior > 0:
            return ((self.valor - self.valor_anterior) / self.valor_anterior) * 100
        return 0
    
    @property
    def tendencia(self):
        variacion = self.variacion
        if variacion > 0.1:
            return 'sube'
        elif variacion < -0.1:
            return 'baja'
        return 'estable'
    
    @property
    def necesita_actualizacion(self):
        if not self.ultima_actualizacion_automatica:
            return True
        return (timezone.now() - self.ultima_actualizacion_automatica).total_seconds() > 86400

class HistorialTasas(models.Model):
    tasa = models.ForeignKey(TasaCambio, on_delete=models.CASCADE)
    valor = models.DecimalField(max_digits=15, decimal_places=8)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Historial de Tasa'
        verbose_name_plural = 'Historial de Tasas'
        ordering = ['-fecha_registro']