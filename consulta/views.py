from django.shortcuts import render, redirect
from login.decorators import admin_required
from inventario.models import Inventario
from reparacion.models import Reparacion
from venta.models import Client, Factura
from django.core.paginator import Paginator
from django.contrib import messages
from datetime import datetime, time
from django.db.models import Sum
import json
from django.db.models.functions import TruncMonth, TruncWeek, TruncDay
from django.db.models import Count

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

# Create your views here.
@admin_required
def consultar_inventario(request):
    inventario = []
    if request.method == 'GET':
        if 'inventario_pop' in request.session:
            inventario_pop = request.session['inventario_pop']
            inventario = Inventario.objects.filter(id__in=inventario_pop)
    elif request.method == 'POST':
        equipo = request.POST.get('equipo', '')
        user_type = request.POST.get('user_type', '')
        table_search = request.POST.get('table_search', '')

        # Define a dictionary to map user_type to the corresponding field in the model
        user_type_field_map = {
            'codigo': 'codigo__iexact',
            'articulo': 'articulo__iexact',
            'marca': 'marca__iexact',
            'modelo': 'modelo__iexact',
            'no_serie': 'no_serie__iexact',
            'cantidad': 'cantidad',
            'costo': 'costo'
        }

        # Initialize the query parameters
        query_params = {'categoria': equipo}

        # If table_search is not empty, add the corresponding field to the query parameters
        if table_search:
            query_params[user_type_field_map.get(user_type)] = table_search

        # Query the database
        inventario = Inventario.objects.filter(**query_params).exclude(is_active=False)
        request.session['inventario_pop'] = list(inventario.values_list('id', flat=True))

    page_obj = paginate_queryset(request, inventario, 5)
    return render(request, 'consulta/inventario.html', {'username': request.user.username, 'user_type': request.user.user_type, 'inventario': page_obj})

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
    if request.method == 'GET':

        return render(request, 'consulta/dashboard.html', {'username': request.user.username})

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
    
    # Calculate total quantity and group by a time period
    facturas = Factura.objects.filter(fecha_creacion__range=(fecha_inicio, fecha_final))
    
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

    return render(request, 'consulta/venta.html', {
        'username': request.user.username,
        'user_type': request.user.user_type,
        'sales_data': datos_json,
        'top_items_data': top_items_json,
    })