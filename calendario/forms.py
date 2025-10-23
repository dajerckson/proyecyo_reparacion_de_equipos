from django import forms
from django.core.exceptions import ValidationError
from .models import Evento
from django.utils import timezone
import datetime

class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = [
            'nombre', 'descripcion', 'fecha_inicio', 'fecha_fin', 
            'recurrencia', 'fecha_recurrencia_fin', 'imagen', 'comentarios'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del evento'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción del evento'
            }),
            'fecha_inicio': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'fecha_fin': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'recurrencia': forms.Select(attrs={
                'class': 'form-control'
            }),
            'fecha_recurrencia_fin': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'imagen': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'comentarios': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Comentarios adicionales'
            }),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio')
        fecha_fin = cleaned_data.get('fecha_fin')
        recurrencia = cleaned_data.get('recurrencia')
        fecha_recurrencia_fin = cleaned_data.get('fecha_recurrencia_fin')
        
        if fecha_inicio and fecha_fin:
            if fecha_fin <= fecha_inicio:
                raise ValidationError(
                    "La fecha de fin debe ser posterior a la fecha de inicio."
                )
            
            # Verificar que no sea en el pasado
            if fecha_inicio < timezone.now():
                raise ValidationError(
                    "No se pueden crear eventos en fechas pasadas."
                )
        
        if recurrencia != 'ninguna' and not fecha_recurrencia_fin:
            raise ValidationError(
                "Debe especificar una fecha de fin para eventos recurrentes."
            )
        
        if recurrencia != 'ninguna' and fecha_recurrencia_fin:
            if fecha_recurrencia_fin <= fecha_fin:
                raise ValidationError(
                    "La fecha de fin de recurrencia debe ser posterior a la fecha de fin del evento."
                )
        
        return cleaned_data