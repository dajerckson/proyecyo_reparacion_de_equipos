from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.conf import settings
import json

class Evento(models.Model):
    RECURRENCIA_OPCIONES = [
        ('ninguna', 'Ninguna'),
        ('diaria', 'Diaria'),
        ('semanal', 'Semanal'),
        ('mensual', 'Mensual'),
        ('anual', 'Anual'),
    ]
    
    nombre = models.CharField(max_length=200, verbose_name="Nombre del evento")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")
    fecha_inicio = models.DateTimeField(verbose_name="Fecha de inicio")
    fecha_fin = models.DateTimeField(verbose_name="Fecha de fin")
    recurrencia = models.CharField(
        max_length=10, 
        choices=RECURRENCIA_OPCIONES, 
        default='ninguna',
        verbose_name="Recurrencia"
    )
    fecha_recurrencia_fin = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="Fin de recurrencia"
    )
    imagen = models.ImageField(
        upload_to='eventos/', 
        null=True, 
        blank=True, 
        verbose_name="Imagen"
    )
    comentarios = models.TextField(blank=True, verbose_name="Comentarios")
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # Usa el modelo de usuario configurado
        on_delete=models.CASCADE, 
        related_name='eventos'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"
        ordering = ['fecha_inicio']
    
    def clean(self):
        if self.fecha_inicio and self.fecha_fin:
            if self.fecha_fin <= self.fecha_inicio:
                raise ValidationError({
                    'fecha_fin': 'La fecha de fin debe ser posterior a la fecha de inicio.'
                })
        
        if self.recurrencia != 'ninguna' and not self.fecha_recurrencia_fin:
            raise ValidationError({
                'fecha_recurrencia_fin': 'Debe especificar una fecha de fin para eventos recurrentes.'
            })
    
    def __str__(self):
        return self.nombre
    
    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'fecha_inicio': self.fecha_inicio.isoformat(),
            'fecha_fin': self.fecha_fin.isoformat(),
            'recurrencia': self.recurrencia,
            'imagen': self.imagen.url if self.imagen else None,
            'comentarios': self.comentarios,
        }