from django.shortcuts import render, redirect
from login.decorators import admin_required
from inventario.models import Inventario
from reparacion.models import Reparacion
from venta.models import Client, Factura
from django.core.paginator import Paginator
from django.contrib import messages
from datetime import datetime, time, timedelta
from django.db.models import Sum, Count, Q
import json
from django.db.models.functions import TruncMonth, TruncWeek, TruncDay
import calendar
from datetime import date

# AÑADE ESTA IMPORTACIÓN
from .graficos_3d import generar_graficos_interactivos, generar_grafico_barras_3d, generar_grafico_circular_3d

# Función auxiliar para nombres de categorías
def obtener_nombre_categoria(codigo):
    """Devuelve el nombre completo de la categoría"""
    categorias = {
        'TEL': 'Teléfonos',
        'COM': 'Computadoras', 
        'RPC': 'Repuestos de Computadoras',
        'RPT': 'Repuestos de Teléfonos',
        'ASE': 'Accesorios'
    }
    return categorias.get(codigo, codigo)

# Helper function to handle pagination
def paginate_queryset(request, queryset, page_size=15):
    paginator = Paginator(queryset, page_size)
    page_number = request.GET.get('page', 1)
    return paginator.get_page(page_number)

# Helper function to handle search and filtering
def handle_search(model, search_value, user_type):
    if not search_value:
        return model.objects.all().exclude(is_active=False).order_by('-id')
    return model.objects.filter(**{user_type + '__iexact': search_value}).exclude(is_active=False)

@admin_required
def consultar_inventario(request):
    inventario = []
    categoria = request.GET.get('categoria', '')
    search_term = request.GET.get('search', '')
    
    if request.method == 'GET':
        if 'inventario_pop' in request.session:
            inventario_pop = request.session['inventario_pop']
            inventario = Inventario.objects.filter(id__in=inventario_pop)
        else:
            inventario = Inventario.objects.all().exclude(is_active=False)
            
            # Aplicar filtros
            if categoria:
                inventario = inventario.filter(categoria=categoria)
            if search_term:
                inventario = inventario.filter(
                    Q(articulo__icontains=search_term) |
                    Q(codigo__icontains=search_term) |
                    Q(marca__icontains=search_term) |
                    Q(modelo__icontains=search_term)
                )
                
    elif request.method == 'POST':
        equipo = request.POST.get('equipo', '')
        user_type = request.POST.get('user_type', '')
        table_search = request.POST.get('table_search', '')

        user_type_field_map = {
            'codigo': 'codigo__iexact',
            'articulo': 'articulo__iexact',
            'marca': 'marca__iexact',
            'modelo': 'modelo__iexact',
            'no_serie': 'no_serie__iexact',
            'cantidad': 'cantidad',
            'costo': 'costo'
        }

        query_params = {}
        if equipo:
            query_params['categoria'] = equipo

        if table_search:
            query_params[user_type_field_map.get(user_type)] = table_search

        inventario = Inventario.objects.filter(**query_params).exclude(is_active=False)
        request.session['inventario_pop'] = list(inventario.values_list('id', flat=True))

    page_obj = paginate_queryset(request, inventario, 10)
    
    # Obtener estadísticas por categoría
    categorias_stats = Inventario.objects.values('categoria').annotate(
        total=Count('id'),
        total_cantidad=Sum('cantidad')
    ).order_by('categoria')

    return render(request, 'consulta/inventario.html', {
        'username': request.user.username, 
        'user_type': request.user.user_type, 
        'inventario': page_obj,
        'categoria_seleccionada': categoria,
        'categorias_stats': categorias_stats,
        'search_term': search_term
    })

@admin_required
def consultar_reparacion(request):
    if request.method == 'POST':
        search_term = request.POST.get('table_search', '')
        user_type = request.POST.get('user_type', '')
        if not search_term:
            messages.error(request, 'Introduzca texto.')
            return redirect('consulta_reparacion')
        
        reparaciones_list = Reparacion.objects.filter(**{user_type + '__iexact': search_term}).exclude(is_active=False)
    else:
        reparaciones_list = Reparacion.objects.all().exclude(is_active=False).order_by('-id')

    page_obj = paginate_queryset(request, reparaciones_list)
    return render(request, 'consulta/reparacion.html', {'username': request.user.username, 'user_type': request.user.user_type, 'reparaciones': page_obj})

@admin_required
def consultar_cliente(request):
    if request.method == 'POST':
        search_term = request.POST.get('table_search', '')
        user_type = request.POST.get('user_type', '')
        if not search_term:
            messages.error(request, 'Introduzca texto.')
            return redirect('consultar_cliente')
        
        clients_list = Client.objects.filter(**{user_type + '__iexact': search_term})
    else:
        clients_list = Client.objects.all().order_by('-id')

    page_obj = paginate_queryset(request, clients_list)
    return render(request, 'consulta/cliente.html', {'username': request.user.username, 'user_type': request.user.user_type, 'cliente': page_obj})

@admin_required
def consultar_dashboard(request):
    # Obtener parámetros de fecha
    fecha_filtro = request.GET.get('fecha_filtro', 'mes_actual')
    fecha_inicio_str = request.GET.get('fecha_inicio', '')
    fecha_fin_str = request.GET.get('fecha_fin', '')
    comparar = request.GET.get('comparar', '')
    
    # Configurar fechas según el filtro
    hoy = date.today()
    
    if fecha_filtro == 'mes_anterior':
        # Mes anterior
        if hoy.month == 1:
            fecha_inicio = date(hoy.year - 1, 12, 1)
        else:
            fecha_inicio = date(hoy.year, hoy.month - 1, 1)
        ultimo_dia = calendar.monthrange(fecha_inicio.year, fecha_inicio.month)[1]
        fecha_final = fecha_inicio.replace(day=ultimo_dia)
        periodo_display = fecha_final.strftime('%m/%Y')  # Solo mes y año
    
    elif fecha_filtro == 'año_actual':
        # Año completo actual
        fecha_inicio = date(hoy.year, 1, 1)
        fecha_final = date(hoy.year, 12, 31)
        periodo_display = f"Año {hoy.year}"
    
    elif fecha_filtro == 'año_anterior':
        # Año anterior
        fecha_inicio = date(hoy.year - 1, 1, 1)
        fecha_final = date(hoy.year - 1, 12, 31)
        periodo_display = f"Año {hoy.year - 1}"
    
    elif fecha_filtro == 'personalizado' and fecha_inicio_str and fecha_fin_str:
        # Fechas personalizadas
        fecha_inicio = datetime.strptime(fecha_inicio_str, '%Y-%m-%d').date()
        fecha_final = datetime.strptime(fecha_fin_str, '%Y-%m-%d').date()
        periodo_display = fecha_final.strftime('%d/%m/%Y')  # Solo fecha final
    
    else:
        # Mes actual (por defecto)
        fecha_inicio = hoy.replace(day=1)
        ultimo_dia = calendar.monthrange(hoy.year, hoy.month)[1]
        fecha_final = hoy.replace(day=ultimo_dia)
        fecha_filtro = 'mes_actual'
        periodo_display = fecha_final.strftime('%m/%Y')  # Solo mes y año

    # Calcular estadísticas
    numero_clientes = Client.objects.count()
    numero_productos = Inventario.objects.count()
    
    # Ventas del mes actual
    facturas_mes_actual = Factura.objects.filter(
        fecha_creacion__range=(hoy.replace(day=1), hoy.replace(day=calendar.monthrange(hoy.year, hoy.month)[1]))
    )
    ventas_mes_actual = facturas_mes_actual.aggregate(total=Sum('cantidad'))['total'] or 0
    
    # Nuevos pedidos (reparaciones del mes)
    reparaciones_mes_actual = Reparacion.objects.filter(
        fecha_creacion__range=(hoy.replace(day=1), hoy.replace(day=calendar.monthrange(hoy.year, hoy.month)[1]))
    ).count()

    # Datos para los gráficos según el filtro seleccionado
    facturas = Factura.objects.filter(fecha_creacion__range=(fecha_inicio, fecha_final))
    
    # Calcular total de ventas del período
    total_ventas_periodo = facturas.aggregate(total=Sum('cantidad'))['total'] or 0

    # Datos para comparación si se solicita
    datos_comparacion = None
    grafico_comparacion_barras = None
    grafico_comparacion_circular = None
    
    if comparar:
        if fecha_filtro == 'mes_actual':
            # Comparar con mes anterior
            if hoy.month == 1:
                fecha_inicio_comp = date(hoy.year - 1, 12, 1)
                fecha_final_comp = date(hoy.year - 1, 12, 31)
            else:
                fecha_inicio_comp = date(hoy.year, hoy.month - 1, 1)
                ultimo_dia_comp = calendar.monthrange(fecha_inicio_comp.year, fecha_inicio_comp.month)[1]
                fecha_final_comp = fecha_inicio_comp.replace(day=ultimo_dia_comp)
            
            periodo_anterior = fecha_final_comp.strftime('%m/%Y')  # Solo mes y año
            
            facturas_comp = Factura.objects.filter(fecha_creacion__range=(fecha_inicio_comp, fecha_final_comp))
            
            # Obtener datos para gráficos de comparación
            top_items_comp = list(facturas_comp.values('articulo').annotate(cantidad_total=Sum('cantidad')).order_by('-cantidad_total')[:10])
            
            # Generar gráficos para el período de comparación
            if top_items_comp:
                grafico_comparacion_barras = generar_grafico_barras_3d(top_items_comp, periodo_anterior)
                grafico_comparacion_circular = generar_grafico_circular_3d(top_items_comp)
            
            datos_comparacion = {
                'fecha_inicio': fecha_inicio_comp,
                'fecha_final': fecha_final_comp,
                'total_ventas': facturas_comp.aggregate(total=Sum('cantidad'))['total'] or 0,
                'sales_data': list(facturas_comp.annotate(period=TruncMonth('fecha_creacion')).values('period').annotate(total_sales=Sum('cantidad')).order_by('period')),
                'top_items': top_items_comp,
                'periodo_display': periodo_anterior
            }

    # Check the date range to decide the granularity of the graph
    date_diff = fecha_final - fecha_inicio
    if date_diff.days <= 7:
        # Group by day
        sales_data = facturas.annotate(period=TruncDay('fecha_creacion')).values('period').annotate(total_sales=Sum('cantidad')).order_by('period')
    elif date_diff.days <= 90:
        # Group by week
        sales_data = facturas.annotate(period=TruncWeek('fecha_creacion')).values('period').annotate(total_sales=Sum('cantidad')).order_by('period')
    else:
        # Group by month
        sales_data = facturas.annotate(period=TruncMonth('fecha_creacion')).values('period').annotate(total_sales=Sum('cantidad')).order_by('period')
    
    # Also get the top selling items for the pie chart
    top_items = facturas.values('articulo').annotate(cantidad_total=Sum('cantidad')).order_by('-cantidad_total')[:10]
    
    # Prepare data for JSON serialization
    datos_json = json.dumps(list(sales_data), default=str)
    top_items_json = json.dumps(list(top_items), default=str)

    # AÑADE ESTAS LÍNEAS PARA GENERAR LOS GRÁFICOS 3D MEJORADOS
    graficos_3d = generar_graficos_interactivos([], list(top_items), periodo_display)

    return render(request, 'consulta/dashboard.html', {
        'username': request.user.username,
        'numero_clientes': numero_clientes, 
        'productos_en_inventario': numero_productos,
        'ventas_mes_actual': ventas_mes_actual,
        'nuevos_pedidos': reparaciones_mes_actual,
        'total_ventas_periodo': total_ventas_periodo,
        'sales_data': datos_json,
        'top_items_data': top_items_json,
        'grafico_barras_3d': graficos_3d['grafico_barras_3d'],
        'grafico_circular_3d': graficos_3d['grafico_circular_3d'],
        'grafico_comparacion_barras': grafico_comparacion_barras,
        'grafico_comparacion_circular': grafico_comparacion_circular,
        'fecha_filtro': fecha_filtro,
        'fecha_inicio': fecha_inicio_str or fecha_inicio.isoformat(),
        'fecha_fin': fecha_fin_str or fecha_final.isoformat(),
        'fecha_inicio_display': fecha_inicio.strftime('%d/%m/%Y'),
        'fecha_fin_display': fecha_final.strftime('%d/%m/%Y'),
        'periodo_display': periodo_display,  # NUEVO: Para mostrar en gráficos
        'datos_comparacion': datos_comparacion,
        'comparar': comparar
    })

@admin_required
def consultar_venta(request):
    fecha_inicio = datetime.combine(datetime.today(), time.min)
    fecha_final = datetime.now()

    if request.method == 'POST':
        date_begin_str = request.POST.get('date_begin', '')
        date_end_str = request.POST.get('date_end', '')
        
        if date_begin_str:
            fecha_inicio = datetime.strptime(date_begin_str, '%Y-%m-%d')
        if date_end_str:
            fecha_final = datetime.strptime(date_end_str, '%Y-%m-%d')
    
    facturas = Factura.objects.filter(fecha_creacion__range=(fecha_inicio, fecha_final))
    
    date_diff = fecha_final - fecha_inicio
    if date_diff.days <= 7:
        sales_data = facturas.annotate(period=TruncDay('fecha_creacion')).values('period').annotate(total_sales=Sum('cantidad')).order_by('period')
    elif date_diff.days <= 90:
        sales_data = facturas.annotate(period=TruncWeek('fecha_creacion')).values('period').annotate(total_sales=Sum('cantidad')).order_by('period')
    else:
        sales_data = facturas.annotate(period=TruncMonth('fecha_creacion')).values('period').annotate(total_sales=Sum('cantidad')).order_by('period')
        
    top_items = facturas.values('articulo').annotate(cantidad_total=Sum('cantidad')).order_by('-cantidad_total')[:10]
    
    datos_json = json.dumps(list(sales_data), default=str)
    top_items_json = json.dumps(list(top_items), default=str)

    return render(request, 'consulta/venta.html', {
        'username': request.user.username,
        'user_type': request.user.user_type,
        'sales_data': datos_json,
        'top_items_data': top_items_json,
    })

# AÑADE ESTA FUNCIÓN SI QUIERES MANTENERLA
@admin_required
def inventario_detalle(request):
    """Vista detallada del inventario"""
    # Obtener estadísticas por categoría
    categorias = Inventario.objects.values('categoria').annotate(
        total=Count('id')
    ).order_by('categoria')
    
    # Formatear categorías para el template
    categorias_formateadas = []
    for cat in categorias:
        categorias_formateadas.append({
            'nombre': cat['categoria'],
            'total': cat['total']
        })
    
    # Obtener todos los productos
    inventario = Inventario.objects.all().order_by('categoria', 'articulo')
    
    return render(request, 'consulta/inventario_detalle.html', {
        'username': request.user.username,
        'user_type': request.user.user_type,
        'categorias': categorias_formateadas,
        'inventario': inventario
    })