from login.decorators import admin_required, employee_denied
from django.shortcuts import render, redirect, get_object_or_404
from django.core.exceptions import ObjectDoesNotExist
from django.core.paginator import Paginator
from django.contrib import messages
from django.conf import settings
from django.db.models import Sum
from django.core.mail import EmailMessage
from venta.models import Client, N_Recibo, T_Lista, Factura, Totales, Cliente_atendido
from correo.models import Correo_enviado, Correo_no_enviado
from configuracion.models import Impuesto, Dolar, TasaCambio
from inventario.models import Inventario
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
import datetime
import requests
import io
import os
from django.http import JsonResponse
from bs4 import BeautifulSoup
from decimal import Decimal


# Create your views here.

def impuesto():
    try:
        impuesto = Impuesto.objects.get(id=1)
        return impuesto.is_active
    except Impuesto.DoesNotExist:
        return False

def dolar_valor():
    try:
        dolar = Dolar.objects.get(id=1)
        return dolar.is_active
    except Dolar.DoesNotExist:
        return False

def get_last_n_factura():
    try:
        last_n_recibo = N_Recibo.objects.latest('id')
        last_n_factura = last_n_recibo.n_recibo
        return last_n_factura + 1
    except ObjectDoesNotExist:
        return 1

def suma_total(request):
    try:
        last = request.session['last']
        total = T_Lista.objects.filter(n_recibo_id=last).aggregate(
            total=Sum('total'))['total']
        return total if total is not None else 0
    except KeyError:
        return 0

# NUEVA FUNCIÓN PARA OBTENER TASAS ACTUALIZADAS
def obtener_tasas_para_venta():
    """
    Obtiene tasas actualizadas para usar en el módulo de ventas
    """
    try:
        # Intentar actualizar tasas automáticamente al iniciar venta
        actualizar_tasas_automatico()
    except:
        # Si falla, usar las tasas existentes
        pass
    
    # Obtener tasas actuales
    tasas = TasaCambio.objects.all()
    iva = Impuesto.objects.first()
    
    return {
        'tasas': tasas,
        'iva': iva
    }

# NUEVA FUNCIÓN PARA ACTUALIZAR TASAS AUTOMÁTICAMENTE
def actualizar_tasas_automatico():
    """
    Función para actualizar tasas automáticamente desde el BCV
    """
    try:
        url = "https://www.bcv.org.ve/tasas-informativas-sistema-bancario"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Mapeo de monedas a buscar en la página del BCV
        monedas_bcv = {
            'USD': 'dólar',
            'EUR': 'euro', 
            'CNY': 'yuan',
            'TRY': 'lira',
            'RUB': 'rublo'
        }
        
        # Buscar las tasas en la página
        tasas_actualizadas = []
        
        for codigo, nombre in monedas_bcv.items():
            try:
                # Buscar elemento que contenga el nombre de la moneda
                elemento = soup.find(text=lambda t: nombre in t.lower() if t else False)
                if elemento:
                    # Buscar el valor numérico cercano
                    parent = elemento.find_parent()
                    if parent:
                        texto_completo = parent.get_text()
                        # Extraer número (simplificado)
                        import re
                        numeros = re.findall(r'[\d,]+', texto_completo)
                        if numeros:
                            valor_str = numeros[0].replace(',', '.')
                            try:
                                valor = Decimal(valor_str)
                                tasas_actualizadas.append((codigo, valor))
                            except:
                                continue
            except:
                continue
        
        # Actualizar tasas en la base de datos
        for codigo, nuevo_valor in tasas_actualizadas:
            tasa, created = TasaCambio.objects.get_or_create(moneda=codigo)
            if tasa.valor != nuevo_valor:
                tasa.valor_anterior = tasa.valor
                tasa.valor = nuevo_valor
                
                # Asignar íconos
                iconos = {
                    'USD': 'fas fa-dollar-sign',
                    'EUR': 'fas fa-euro-sign',
                    'CNY': 'fas fa-yen-sign',
                    'TRY': 'fas fa-lira-sign',
                    'RUB': 'fas fa-ruble-sign',
                    'PETRO': 'fas fa-gas-pump'
                }
                tasa.icono = iconos.get(codigo, 'fas fa-money-bill-wave')
                tasa.save()
        
        # Actualizar Petro (valor fijo o de otra fuente)
        petro, created = TasaCambio.objects.get_or_create(moneda='PETRO')
        # Aquí puedes agregar la lógica para obtener el valor del Petro
        
        return True, "Tasas actualizadas correctamente"
        
    except requests.RequestException as e:
        return False, f"Error de conexión: {str(e)}"
    except Exception as e:
        return False, f"Error al actualizar tasas: {str(e)}"

@admin_required
def client(request):
    if request.method == 'GET':
        return render(request, 'venta/consultar_cliente.html', {
            'username': request.user.username, 
            'user_type': request.user.user_type
        })

    elif request.method == 'POST':
        cedula = request.POST['cedula']
        request.session['cedula'] = cedula
        if Client.objects.filter(cedula=cedula).exists():
            request.session['last'] = get_last_n_factura()
            # Inicializar moneda seleccionada como USD por defecto
            request.session['moneda_seleccionada'] = 'USD'
            return redirect('facturar_cliente')
        else:
            messages.error(request, 'Cliente no existe.')
            return redirect('cliente')

@admin_required
def cancelar(request):
    return redirect('cliente')

@admin_required
def facturar_cliente(request):
    if request.method == 'GET':
        if 'inventario_ids' in request.session:
            inventario_ids = request.session['inventario_ids']
            inventario = Inventario.objects.filter(id__in=inventario_ids)
        else:
            inventario = Inventario.objects.none()

    elif request.method == 'POST':
        equipo = request.POST['equipo']
        user_type = request.POST['user_type']
        table_search = request.POST['table_search']

        # Define a dictionary to map user_type to the corresponding field in the model
        user_type_field_map = {
            'codigo': 'codigo__icontains',
            'articulo': 'articulo__icontains',
            'marca': 'marca__icontains',
            'modelo': 'modelo__icontains',
            'no_serie': 'no_serie__icontains',
            'cantidad': 'cantidad',
            'costo': 'costo'
        }

        # Initialize the query parameters
        query_params = {'categoria': equipo}

        # If table_search is not empty, add the corresponding field to the query parameters
        if table_search != '':
            if user_type in ['cantidad', 'costo']:
                try:
                    query_params[user_type] = int(table_search)
                except ValueError:
                    query_params[user_type] = 0
            else:
                query_params[user_type_field_map[user_type]] = table_search

        # Query the database
        inventario = Inventario.objects.filter(
            **query_params).exclude(is_active=False)
        request.session['inventario_ids'] = list(
            inventario.values_list('id', flat=True))

    paginator = Paginator(inventario, 5)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    last = request.session.get('last', 1)
    registro = T_Lista.objects.filter(n_recibo_id=last)
    is_active = impuesto()
    sub_total = suma_total(request)
    
    try:
        nombre_iva = Impuesto.objects.get(id=1).iva
    except Impuesto.DoesNotExist:
        nombre_iva = 'IVA'
        
    iva = 0
    dolar_is_active = dolar_valor()
    
    try:
        dolar = float(Dolar.objects.get(id=1).valor)
    except Dolar.DoesNotExist:
        dolar = 1.0
        
    if is_active:
        try:
            i = float(Impuesto.objects.get(id=1).valor) / 100
            iva = sub_total * i
        except Impuesto.DoesNotExist:
            iva = 0
            
    total = sub_total + iva
    dolar = 1 if dolar == 0 else dolar
    total_dolar = round(float(total / dolar), 2) if dolar > 0 else 0
    
    request.session['sub_total'] = sub_total
    request.session['iva'] = iva
    request.session['total'] = total
    
    # OBTENER TASAS ACTUALIZADAS PARA LA VENTA
    tasas_data = obtener_tasas_para_venta()
    
    # Obtener moneda seleccionada de la sesión
    moneda_seleccionada = request.session.get('moneda_seleccionada', 'USD')
    
    # Obtener contexto del cliente
    contexto_dict = contexto(request)
    cliente = contexto_dict.get('cliente', '')
    cedula = contexto_dict.get('cedula', '')
    
    return render(request, 'venta/facturar_cliente.html', {
        'username': request.user.username,
        'user_type': request.user.user_type,
        'inventario': page_obj,
        'lista': registro,
        'sub_total': sub_total,
        'nombre_iva': nombre_iva,
        'iva': iva,
        'total': total,
        'total_dolar': total_dolar,
        'moneda_seleccionada': moneda_seleccionada,
        'cliente': cliente,
        'cedula': cedula,
        'dolar': dolar,
        'dolar_is_active': dolar_is_active,
        'is_active': is_active,
        'tasas': tasas_data['tasas'],
        'iva_obj': tasas_data['iva']
    })

def contexto(request):
    try:
        cedula = request.session['cedula']
        cliente = Client.objects.get(cedula=cedula)
        return {'cliente': cliente.username, 'cedula': cedula}
    except (KeyError, Client.DoesNotExist):
        return {'cliente': '', 'cedula': ''}

@admin_required
def agregar(request, id):
    if request.method == 'GET':
        inventario = get_object_or_404(Inventario, id=id)
        last = request.session.get('last', 1)
        
        # Verificar si el producto ya existe en la lista
        if T_Lista.objects.filter(n_recibo_id=last, articulo=inventario.articulo).exists():
            messages.error(request, 'Producto ya existe en la lista.')
            return redirect('facturar_cliente')
        else:
            # Crear nuevo item en la lista
            T_Lista.objects.create(
                n_recibo_id=last,
                articulo=inventario.articulo,
                cantidad=1,
                costo_unidad=inventario.costo,
                total=inventario.costo,
                inventario=inventario
            )
            messages.success(request, 'Producto agregado correctamente.')
            return redirect('facturar_cliente')

@admin_required
def eliminar(request, id):
    if request.method == 'GET':
        producto = get_object_or_404(T_Lista, id=id)
        producto.delete()
        messages.success(request, 'Producto eliminado correctamente.')
        return redirect('facturar_cliente')

@admin_required
def editar(request, id):
    if request.method == 'GET':
        producto = get_object_or_404(T_Lista, id=id)
        return render(request, 'venta/editar_articulo.html', {
            'username': request.user.username,
            'user_type': request.user.user_type,
            'producto': producto
        })
    
    elif request.method == 'POST':
        producto = get_object_or_404(T_Lista, id=id)
        cantidad = int(request.POST.get('cantidad', 1))
        
        if cantidad > 0 and cantidad <= producto.inventario.cantidad:
            producto.cantidad = cantidad
            producto.total = producto.costo_unidad * cantidad
            producto.save()
            messages.success(request, 'Producto actualizado correctamente.')
        else:
            messages.error(request, 'Cantidad no válida o excede el stock disponible.')
        
        return redirect('facturar_cliente')

@admin_required
def cancelar_editar(request):
    return redirect('facturar_cliente')

@admin_required
def cancelar_facturar(request):
    last = request.session.get('last', 1)
    T_Lista.objects.filter(n_recibo_id=last).delete()
    messages.success(request, 'Compra cancelada correctamente.')
    return redirect('cliente')

@admin_required
def facturar(request):
    if request.method == 'GET':
        last = request.session.get('last', 1)
        if T_Lista.objects.filter(n_recibo_id=last).exists():
            # Crear número de recibo
            n_recibo = N_Recibo.objects.create(n_recibo=last)
            
            # Obtener datos del cliente
            cedula = request.session.get('cedula')
            cliente = get_object_or_404(Client, cedula=cedula)
            
            # Calcular totales
            sub_total = request.session.get('sub_total', 0)
            iva = request.session.get('iva', 0)
            total = request.session.get('total', 0)
            
            # Crear factura
            Factura.objects.create(
                n_recibo=n_recibo,
                articulo="Venta múltiple",
                cantidad=1,
                costo_unidad=total,
                total=total,
                inventario=None
            )
            
            # Crear totales
            Totales.objects.create(
                n_recibo=n_recibo,
                sub_total=sub_total,
                iva=iva,
                total=total
            )
            
            # Crear cliente atendido
            Cliente_atendido.objects.create(
                n_recibo=n_recibo,
                nombre_cliente=cliente.username,
                cedula=cliente.cedula,
                cliente=cliente,
                sub_total=sub_total,
                iva=iva,
                total=total
            )
            
            messages.success(request, 'Factura generada correctamente.')
            
            # Limpiar session
            request.session.flush()
            
            return redirect('recibo', id=n_recibo.id)
        else:
            messages.error(request, 'No hay productos en la lista.')
            return redirect('facturar_cliente')

@admin_required
def recibo(request, id):
    n_recibo = get_object_or_404(N_Recibo, id=id)
    facturas = Factura.objects.filter(n_recibo=n_recibo)
    totales = get_object_or_404(Totales, n_recibo=n_recibo)
    cliente_atendido = get_object_or_404(Cliente_atendido, n_recibo=n_recibo)
    
    return render(request, 'venta/recibo.html', {
        'username': request.user.username,
        'user_type': request.user.user_type,
        'n_recibo': n_recibo,
        'facturas': facturas,
        'totales': totales,
        'cliente_atendido': cliente_atendido
    })

# NUEVA VISTA PARA CAMBIAR MONEDA
@admin_required
def cambiar_moneda(request):
    if request.method == 'POST':
        moneda = request.POST.get('moneda', 'USD')
        request.session['moneda_seleccionada'] = moneda
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            # Calcular total en la nueva moneda
            total = request.session.get('total', 0)
            try:
                tasa_seleccionada = TasaCambio.objects.get(moneda=moneda)
                total_moneda = round(float(total / float(tasa_seleccionada.valor)), 2) if tasa_seleccionada.valor else 0
                
                return JsonResponse({
                    'success': True,
                    'moneda': moneda,
                    'total_moneda': total_moneda,
                    'tasa_valor': float(tasa_seleccionada.valor)
                })
            except TasaCambio.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Moneda no encontrada'})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'})

# NUEVA VISTA PARA ACTUALIZAR TASAS EN TIEMPO REAL
@admin_required
def actualizar_tasas_venta(request):
    if request.method == 'POST':
        try:
            exito, mensaje = actualizar_tasas_automatico()
            return JsonResponse({
                'success': exito, 
                'message': mensaje
            })
        except Exception as e:
            return JsonResponse({
                'success': False, 
                'message': f'Error: {str(e)}'
            })
    return JsonResponse({'success': False})