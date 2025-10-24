from django import forms
from .models import Transaccion, FacturaFinanzas, AlertaFiscal, ItemFacturaFinanzas

class TransaccionForm(forms.ModelForm):
    class Meta:
        model = Transaccion
        fields = ['tipo', 'categoria', 'monto', 'descripcion', 'fecha_vencimiento', 
                 'estado', 'impuesto', 'cliente_nombre', 'referencia_venta', 'referencia_reparacion']
        widgets = {
            'fecha_vencimiento': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'monto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'impuesto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'cliente_nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'referencia_venta': forms.TextInput(attrs={'class': 'form-control'}),
            'referencia_reparacion': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        monto = cleaned_data.get('monto')
        impuesto = cleaned_data.get('impuesto', 0)
        
        if monto and impuesto:
            cleaned_data['subtotal'] = monto - impuesto
        
        return cleaned_data

class FacturaForm(forms.ModelForm):
    class Meta:
        model = FacturaFinanzas
        fields = ['cliente_nombre', 'fecha_vencimiento', 'subtotal', 'impuesto', 'referencia_venta']
        widgets = {
            'fecha_vencimiento': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'cliente_nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'subtotal': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'impuesto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'referencia_venta': forms.TextInput(attrs={'class': 'form-control'}),
        }

class ItemFacturaForm(forms.ModelForm):
    class Meta:
        model = ItemFacturaFinanzas
        fields = ['descripcion', 'cantidad', 'precio_unitario', 'impuesto']
        widgets = {
            'descripcion': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control'}),
            'precio_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'impuesto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

class AlertaFiscalForm(forms.ModelForm):
    class Meta:
        model = AlertaFiscal
        fields = ['titulo', 'tipo', 'descripcion', 'fecha_recordatorio', 'fecha_vencimiento']
        widgets = {
            'fecha_recordatorio': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'fecha_vencimiento': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'titulo': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
        }

class ReporteFinancieroForm(forms.Form):
    TIPO_REPORTE_CHOICES = [
        ('TRANSACCIONES', 'Transacciones'),
        ('RENTABILIDAD', 'Análisis de Rentabilidad'),
    ]
    
    PERIODO_CHOICES = [
        ('HOY', 'Hoy'),
        ('SEMANA', 'Esta semana'),
        ('MES', 'Este mes'),
        ('ANIO', 'Este año'),
        ('PERSONALIZADO', 'Personalizado'),
    ]
    
    tipo_reporte = forms.ChoiceField(
        choices=TIPO_REPORTE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    periodo = forms.ChoiceField(
        choices=PERIODO_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    fecha_inicio = forms.DateField(
        required=False, 
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    fecha_fin = forms.DateField(
        required=False, 
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )