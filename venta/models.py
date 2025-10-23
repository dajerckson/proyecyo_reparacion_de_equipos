from django.db import models
from inventario.models import Inventario

class Client(models.Model):
    cedula = models.IntegerField(unique=True)
    username = models.CharField(max_length=50)
    email = models.CharField(max_length=50)

    def __str__(self):
        return self.username

class N_Recibo(models.Model):
    n_recibo = models.IntegerField(unique=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Recibo #{self.n_recibo}"

class T_Lista(models.Model):
    articulo = models.CharField(max_length=50)
    cantidad = models.PositiveIntegerField()
    costo_unidad = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    inventario = models.ForeignKey(Inventario, on_delete=models.CASCADE)
    n_recibo = models.ForeignKey(N_Recibo, on_delete=models.CASCADE)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.articulo

class Factura(models.Model):
    articulo = models.CharField(max_length=50)
    cantidad = models.PositiveIntegerField()
    costo_unidad = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    inventario = models.ForeignKey(Inventario, on_delete=models.SET_NULL, null=True, blank=True)
    n_recibo = models.ForeignKey(N_Recibo, on_delete=models.CASCADE)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Factura {self.n_recibo.n_recibo} - {self.articulo}"

class Totales(models.Model):
    sub_total = models.DecimalField(max_digits=10, decimal_places=2)
    iva = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    n_recibo = models.ForeignKey(N_Recibo, on_delete=models.CASCADE)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Totales Recibo #{self.n_recibo.n_recibo}"

class Cliente_atendido(models.Model):
    nombre_cliente = models.CharField(max_length=100)
    cedula = models.IntegerField()
    n_recibo = models.ForeignKey(N_Recibo, on_delete=models.CASCADE)
    cliente = models.ForeignKey(Client, on_delete=models.CASCADE)
    sub_total = models.DecimalField(max_digits=10, decimal_places=2)
    iva = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre_cliente