from django.db import models

class Proveedor(models.Model):
    cedula = models.CharField(max_length=20, unique=True, verbose_name="Cédula de identidad")
    nombre = models.CharField(max_length=100, verbose_name="Nombre del Proveedor")
    email = models.EmailField(verbose_name="Correo Electrónico")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Proveedor"
        verbose_name_plural = "Proveedores"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.cedula})"