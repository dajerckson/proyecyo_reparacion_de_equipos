from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
import json

from .models import Transaccion, FacturaFinanzas, AlertaFiscal, ReporteRentabilidad
from .forms import TransaccionForm, FacturaForm, AlertaFiscalForm, ReporteFinancieroForm

@login_required
def dashboard_finanzas(request):
    hoy = timezone.now()
    mes_actual = hoy.replace(day=1)
    
    # Estadísticas del mes actual
    ingresos_mes = Transaccion.objects.filter(
        tipo='INGRESO',
        fecha__month=mes_actual.month,
        fecha__year=mes_actual.year
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    egresos_mes = Transaccion.objects.filter(
        tipo='EGRESO',
        fecha__month=mes_actual.month,
        fecha__year=mes_actual.year
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    # Alertas pendientes
    alertas_pendientes = AlertaFiscal.objects.filter(
        completada=False,
        fecha_vencimiento__gte=hoy.date()
    ).order_by('fecha_vencimiento')[:5]
    
    # Facturas pendientes
    facturas_pendientes = FacturaFinanzas.objects.filter(
        estado='PENDIENTE'
    ).order_by('fecha_vencimiento')[:5]
    
    # Transacciones recientes
    transacciones_recientes = Transaccion.objects.all().order_by('-fecha')[:10]
    
    context = {
        'ingresos_mes': ingresos_mes,
        'egresos_mes': egresos_mes,
        'ganancia_mes': ingresos_mes - egresos_mes,
        'alertas_pendientes': alertas_pendientes,
        'facturas_pendientes': facturas_pendientes,
        'transacciones_recientes': transacciones_recientes,
        'today': hoy.date(),
    }
    
    return render(request, 'finanzas/dashboard.html', context)

@login_required
def lista_transacciones(request):
    transacciones = Transaccion.objects.all().order_by('-fecha')
    
    # Filtros
    tipo = request.GET.get('tipo')
    categoria = request.GET.get('categoria')
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')
    
    if tipo:
        transacciones = transacciones.filter(tipo=tipo)
    if categoria:
        transacciones = transacciones.filter(categoria=categoria)
    if fecha_inicio:
        transacciones = transacciones.filter(fecha__date__gte=fecha_inicio)
    if fecha_fin:
        transacciones = transacciones.filter(fecha__date__lte=fecha_fin)
    
    context = {
        'transacciones': transacciones,
    }
    return render(request, 'finanzas/transacciones/lista.html', context)

@login_required
def crear_transaccion(request):
    if request.method == 'POST':
        form = TransaccionForm(request.POST)
        if form.is_valid():
            transaccion = form.save(commit=False)
            transaccion.creado_por = request.user
            transaccion.save()
            messages.success(request, 'Transacción registrada exitosamente.')
            return redirect('finanzas:lista_transacciones')
    else:
        form = TransaccionForm()
    
    return render(request, 'finanzas/transacciones/crear.html', {'form': form})

@login_required
def editar_transaccion(request, pk):
    transaccion = get_object_or_404(Transaccion, pk=pk)
    if request.method == 'POST':
        form = TransaccionForm(request.POST, instance=transaccion)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transacción actualizada exitosamente.')
            return redirect('finanzas:lista_transacciones')
    else:
        form = TransaccionForm(instance=transaccion)
    
    return render(request, 'finanzas/transacciones/editar.html', {'form': form, 'transaccion': transaccion})

@login_required
def eliminar_transaccion(request, pk):
    transaccion = get_object_or_404(Transaccion, pk=pk)
    if request.method == 'POST':
        transaccion.delete()
        messages.success(request, 'Transacción eliminada exitosamente.')
        return redirect('finanzas:lista_transacciones')
    
    return render(request, 'finanzas/transacciones/eliminar.html', {'transaccion': transaccion})

@login_required
def lista_facturas(request):
    facturas = FacturaFinanzas.objects.all().order_by('-fecha_emision')
    estado = request.GET.get('estado')
    
    if estado:
        facturas = facturas.filter(estado=estado)
    
    context = {
        'facturas': facturas,
    }
    return render(request, 'finanzas/facturas/lista.html', context)

@login_required
def detalle_factura(request, pk):
    factura = get_object_or_404(FacturaFinanzas, pk=pk)
    return render(request, 'finanzas/facturas/detalle.html', {'factura': factura})

@login_required
def crear_factura(request):
    if request.method == 'POST':
        form = FacturaForm(request.POST)
        if form.is_valid():
            factura = form.save(commit=False)
            # Generar número de factura automático
            ultima_factura = FacturaFinanzas.objects.order_by('-id').first()
            nuevo_numero = f"F-{timezone.now().strftime('%Y%m%d')}-{(ultima_factura.id + 1) if ultima_factura else 1}"
            factura.numero_factura = nuevo_numero
            factura.total = factura.subtotal + factura.impuesto
            factura.save()
            messages.success(request, 'Factura creada exitosamente.')
            return redirect('finanzas:detalle_factura', pk=factura.id)
    else:
        form = FacturaForm()
    
    return render(request, 'finanzas/facturas/crear.html', {'form': form})

@login_required
def alertas_fiscales(request):
    alertas = AlertaFiscal.objects.all().order_by('fecha_vencimiento')
    
    completadas = request.GET.get('completadas')
    if completadas == 'true':
        alertas = alertas.filter(completada=True)
    elif completadas == 'false':
        alertas = alertas.filter(completada=False)
    
    context = {
        'alertas': alertas,
    }
    return render(request, 'finanzas/alertas/lista.html', context)

@login_required
def crear_alerta_fiscal(request):
    if request.method == 'POST':
        form = AlertaFiscalForm(request.POST)
        if form.is_valid():
            alerta = form.save(commit=False)
            alerta.creado_por = request.user
            alerta.save()
            messages.success(request, 'Alerta fiscal creada exitosamente.')
            return redirect('finanzas:alertas_fiscales')
    else:
        form = AlertaFiscalForm()
    
    return render(request, 'finanzas/alertas/crear.html', {'form': form})

@login_required
def marcar_alerta_completada(request, pk):
    alerta = get_object_or_404(AlertaFiscal, pk=pk)
    alerta.completada = True
    alerta.save()
    messages.success(request, 'Alerta marcada como completada.')
    return redirect('finanzas:alertas_fiscales')

@login_required
def reportes_financieros(request):
    form = ReporteFinancieroForm(request.GET or None)
    datos_reporte = None
    tipo_reporte = None
    
    if form.is_valid():
        tipo_reporte = form.cleaned_data['tipo_reporte']
        periodo = form.cleaned_data['periodo']
        fecha_inicio = form.cleaned_data['fecha_inicio']
        fecha_fin = form.cleaned_data['fecha_fin']
        
        hoy = timezone.now().date()
        if periodo == 'HOY':
            fecha_inicio = hoy
            fecha_fin = hoy
        elif periodo == 'SEMANA':
            fecha_inicio = hoy - timedelta(days=hoy.weekday())
            fecha_fin = fecha_inicio + timedelta(days=6)
        elif periodo == 'MES':
            fecha_inicio = hoy.replace(day=1)
            fecha_fin = (fecha_inicio + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        elif periodo == 'ANIO':
            fecha_inicio = hoy.replace(month=1, day=1)
            fecha_fin = hoy.replace(month=12, day=31)
        
        datos_reporte = generar_reporte(tipo_reporte, fecha_inicio, fecha_fin)
    
    context = {
        'form': form,
        'datos_reporte': datos_reporte,
        'tipo_reporte': tipo_reporte,
    }
    return render(request, 'finanzas/reportes/generar.html', context)

def generar_reporte(tipo_reporte, fecha_inicio, fecha_fin):
    if tipo_reporte == 'TRANSACCIONES':
        return generar_reporte_transacciones(fecha_inicio, fecha_fin)
    elif tipo_reporte == 'RENTABILIDAD':
        return generar_reporte_rentabilidad(fecha_inicio, fecha_fin)
    
    return None

def generar_reporte_rentabilidad(fecha_inicio, fecha_fin):
    ingresos = Transaccion.objects.filter(
        tipo='INGRESO',
        fecha__date__range=[fecha_inicio, fecha_fin]
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    egresos = Transaccion.objects.filter(
        tipo='EGRESO',
        fecha__date__range=[fecha_inicio, fecha_fin]
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    ganancia_neta = ingresos - egresos
    margen_ganancia = (ganancia_neta / ingresos * 100) if ingresos > 0 else 0
    
    rentabilidad_categorias = Transaccion.objects.filter(
        fecha__date__range=[fecha_inicio, fecha_fin]
    ).values('categoria').annotate(
        ingresos=Sum('monto', filter=Q(tipo='INGRESO')),
        egresos=Sum('monto', filter=Q(tipo='EGRESO'))
    )
    
    categorias_data = []
    for cat in rentabilidad_categorias:
        cat_ingresos = cat['ingresos'] or 0
        cat_egresos = cat['egresos'] or 0
        cat_ganancia = cat_ingresos - cat_egresos
        cat_margen = (cat_ganancia / cat_ingresos * 100) if cat_ingresos > 0 else 0
        
        categorias_data.append({
            'categoria': cat['categoria'],
            'ingresos': float(cat_ingresos),
            'egresos': float(cat_egresos),
            'ganancia': float(cat_ganancia),
            'margen': float(cat_margen)
        })
    
    return {
        'tipo': 'RENTABILIDAD',
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
        'ingresos': float(ingresos),
        'egresos': float(egresos),
        'ganancia_neta': float(ganancia_neta),
        'margen_ganancia': float(margen_ganancia),
        'rentabilidad_categorias': categorias_data,
    }

def generar_reporte_transacciones(fecha_inicio, fecha_fin):
    transacciones = Transaccion.objects.filter(
        fecha__date__range=[fecha_inicio, fecha_fin]
    )
    
    transacciones_por_tipo = transacciones.values('tipo').annotate(
        total=Sum('monto'),
        cantidad=Count('id')
    )
    
    transacciones_por_categoria = transacciones.values('categoria').annotate(
        total=Sum('monto'),
        cantidad=Count('id')
    )
    
    return {
        'tipo': 'TRANSACCIONES',
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
        'transacciones_por_tipo': list(transacciones_por_tipo),
        'transacciones_por_categoria': list(transacciones_por_categoria),
        'total_transacciones': transacciones.count(),
    }

@login_required
def api_estadisticas_financieras(request):
    hoy = timezone.now()
    mes_actual = hoy.replace(day=1)
    
    ingresos_ultimos_6_meses = []
    egresos_ultimos_6_meses = []
    meses = []
    
    for i in range(5, -1, -1):
        mes = mes_actual - timedelta(days=30*i)
        mes_str = mes.strftime('%Y-%m')
        meses.append(mes.strftime('%b %Y'))
        
        ingresos = Transaccion.objects.filter(
            tipo='INGRESO',
            fecha__year=mes.year,
            fecha__month=mes.month
        ).aggregate(total=Sum('monto'))['total'] or 0
        
        egresos = Transaccion.objects.filter(
            tipo='EGRESO',
            fecha__year=mes.year,
            fecha__month=mes.month
        ).aggregate(total=Sum('monto'))['total'] or 0
        
        ingresos_ultimos_6_meses.append(float(ingresos))
        egresos_ultimos_6_meses.append(float(egresos))
    
    data = {
        'meses': meses,
        'ingresos': ingresos_ultimos_6_meses,
        'egresos': egresos_ultimos_6_meses,
    }
    
    return JsonResponse(data)