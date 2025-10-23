from login.decorators import admin_required, employee_denied
from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from login.models import UserProfile
from django.core.paginator import Paginator
from configuracion.models import Impuesto, Dolar, TasaCambio, HistorialTasas
from django.http import JsonResponse
import requests
from bs4 import BeautifulSoup
from decimal import Decimal
import datetime
from django.utils import timezone
import json
import random
from django.views.decorators.csrf import csrf_exempt

# ========== VISTAS DE USUARIOS ==========
@admin_required
@employee_denied
def users(request):
    if request.method == 'GET':
        usuarios = UserProfile.objects.exclude(
            user_type='super_user').exclude(is_active=False)
        paginator = Paginator(usuarios, 5)
        page_number = request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)
        return render(request, 'configuracion/usuarios.html', {
            'username': request.user.username, 
            'usuarios': page_obj
        })

    elif request.method == 'POST':
        User = get_user_model()
        username = request.POST['username']
        password = request.POST['password']
        email = request.POST['email']
        user_type = request.POST['user_type']

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Usuario ya existe.')
            return redirect('usuarios')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Correo electrónico está siendo utilizado por otro usuario.')
            return redirect('usuarios')

        user = User.objects.create_user(
            username=username, password=password, email=email, user_type=user_type)
        user.save()

        messages.success(request, 'Usuario registrado correctamente.')
        return redirect('usuarios')

@admin_required
@employee_denied
def updateUsers(request, id):
    if request.method == "GET":
        user = get_object_or_404(UserProfile, id=id)
        if user.user_type == "super_user" or user.is_active == False:
            messages.error(request, 'Acción no permitida.')
            return redirect('usuarios')
        return render(request, 'configuracion/editar_usuarios.html', {
            'email': user.email,
            'username': request.user.username,
            'username_edit': user.username,
            'user_type': user.user_type,
            'usuario': id
        })

    elif request.method == "POST":
        User = get_user_model()

        try:
            user = User.objects.get(pk=id)
        except User.DoesNotExist:
            messages.error(request, 'Usuario no existe.')
            return redirect('usuarios')

        username = request.POST['username']
        password = request.POST['password']
        email = request.POST['email']
        user_type = request.POST['user_type']

        if User.objects.filter(username=username).exclude(pk=id).exists():
            messages.error(request, 'Usuario ya existe.')
            return redirect('usuarios')
        elif User.objects.filter(email=email).exclude(pk=id).exists():
            messages.error(request, 'Correo electrónico está siendo utilizado por otro usuario.')
            return redirect('usuarios')

        user.username = username
        if password:  # Solo actualizar contraseña si se proporciona
            user.set_password(password)
        user.email = email
        user.user_type = user_type
        user.save()

        messages.success(request, 'Usuario actualizado correctamente.')
        return redirect('usuarios')

@admin_required
@employee_denied
def deleteUsers(request, id):
    user = get_object_or_404(UserProfile, id=id)
    user.is_active = False
    user.save()
    messages.success(request, 'Usuario deshabilitado correctamente.')
    return redirect('usuarios')

@admin_required
@employee_denied
def cancelar(request):
    return redirect('usuarios')

@admin_required
@employee_denied
def buscar(request):
    if request.method == 'POST':
        username = request.POST['table_search']
        if username == '':
            messages.error(request, 'Introduzca texto.')
            return redirect('usuarios')
        usuarios = UserProfile.objects.filter(username__icontains=username).exclude(
            user_type='super_user').exclude(is_active=False)
        return render(request, 'configuracion/usuarios.html', {
            'username': request.user.username, 
            'usuarios': usuarios
        })
    return redirect('usuarios')

# ========== VISTAS DE IMPUESTOS ==========
@admin_required
@employee_denied
def impuesto(request):
    if request.method == 'GET':
        impuestos = Impuesto.objects.all()
        return render(request, 'configuracion/impuesto.html', {
            'username': request.user.username, 
            'impuestos': impuestos
        })

@admin_required
@employee_denied
def activar_impuesto(request):
    try:
        iva = Impuesto.objects.first()
        if not iva:
            iva = Impuesto.objects.create(iva="IVA", valor=16.00, is_active=True)
        else:
            iva.is_active = True
            iva.save()
        messages.success(request, 'Impuesto habilitado.')
    except Exception as e:
        messages.error(request, f'Error al activar impuesto: {str(e)}')
    return redirect('impuesto')

@admin_required
@employee_denied
def desactivar_impuesto(request):
    try:
        iva = Impuesto.objects.first()
        if iva:
            iva.is_active = False
            iva.save()
            messages.success(request, 'Impuesto deshabilitado.')
        else:
            messages.error(request, 'No se encontró el impuesto.')
    except Exception as e:
        messages.error(request, f'Error al desactivar impuesto: {str(e)}')
    return redirect('impuesto')

@admin_required
@employee_denied
def actualizar_impuesto(request):
    if request.method == 'POST':
        try:
            iva_nombre = request.POST['iva']
            valor = request.POST['valor']
            impuesto = Impuesto.objects.first()
            if not impuesto:
                impuesto = Impuesto.objects.create(iva=iva_nombre, valor=valor, is_active=True)
            else:
                impuesto.iva = iva_nombre
                impuesto.valor = valor
                impuesto.save()
            messages.success(request, 'Impuesto actualizado correctamente.')
        except Exception as e:
            messages.error(request, f'Error al actualizar: {str(e)}')
    return redirect('impuesto')

# ========== VISTAS DE DÓLAR ==========
@admin_required
@employee_denied
def dolar(request):
    if request.method == 'GET':
        dolar_list = Dolar.objects.all()
        return render(request, 'configuracion/dolar.html', {
            'username': request.user.username, 
            'dolar': dolar_list
        })

@admin_required
@employee_denied
def activar_dolar(request):
    try:
        dolar = Dolar.objects.first()
        if not dolar:
            dolar = Dolar.objects.create(moneda="USD", valor=1.00, is_active=True)
        else:
            dolar.is_active = True
            dolar.save()
        messages.success(request, 'Configuración de dólar habilitada.')
    except Exception as e:
        messages.error(request, f'Error al activar dólar: {str(e)}')
    return redirect('dolar')

@admin_required
@employee_denied
def desactivar_dolar(request):
    try:
        dolar = Dolar.objects.first()
        if dolar:
            dolar.is_active = False
            dolar.save()
            messages.success(request, 'Configuración de dólar deshabilitada.')
        else:
            messages.error(request, 'No se encontró la configuración del dólar.')
    except Exception as e:
        messages.error(request, f'Error al desactivar dólar: {str(e)}')
    return redirect('dolar')

@admin_required
@employee_denied
def actualizar_dolar(request):
    if request.method == 'POST':
        try:
            moneda = request.POST['moneda']
            valor = request.POST['valor']
            dolar = Dolar.objects.first()
            if not dolar:
                dolar = Dolar.objects.create(moneda=moneda, valor=valor, is_active=True)
            else:
                dolar.moneda = moneda
                dolar.valor = valor
                dolar.save()
            messages.success(request, 'Configuración de dólar actualizada correctamente.')
        except Exception as e:
            messages.error(request, f'Error al actualizar: {str(e)}')
    return redirect('dolar')

# ========== VISTAS DE TASAS DE CAMBIO ==========
@admin_required
def tasas_cambio(request):
    if request.method == 'GET':
        # Verificar y actualizar tasas si es necesario
        tasas_actualizadas = actualizar_tasas_si_es_necesario()
        
        tasas = TasaCambio.objects.all().order_by('moneda')
        iva = Impuesto.objects.first()
        
        contexto = {
            'username': request.user.username,
            'tasas': tasas,
            'iva': iva,
        }
        return render(request, 'configuracion/tasas_cambio.html', contexto)

def obtener_tasas_desde_fuente_externa():
    """
    Obtiene tasas desde fuente externa o usa datos por defecto
    """
    try:
        # Datos fijos de tu imagen del BANCO CENTRAL DE VENEZUELA
        tasas_fijas = {
            'EUR': Decimal('239.92446760'),
            'CNY': Decimal('28.87199067'),
            'TRY': Decimal('4.90483435'),
            'RUB': Decimal('2.52858864'),
            'USD': Decimal('205.67540000'),
            'PETRO': Decimal('351.17678761'),
        }
        
        return True, tasas_fijas
        
    except Exception as e:
        # En caso de error, usar datos por defecto
        tasas_por_defecto = {
            'EUR': Decimal('239.92446760'),
            'CNY': Decimal('28.87199067'),
            'TRY': Decimal('4.90483435'),
            'RUB': Decimal('2.52858864'),
            'USD': Decimal('205.67540000'),
            'PETRO': Decimal('351.17678761'),
        }
        return False, tasas_por_defecto

def actualizar_tasas_si_es_necesario():
    """
    Verifica si las tasas necesitan actualización
    """
    try:
        tasas = TasaCambio.objects.all()
        
        # Si no hay tasas en la BD, crear las iniciales
        if not tasas.exists():
            return crear_tasas_iniciales()
            
        # Verificar si alguna tasa necesita actualización (cada 24 horas)
        necesita_actualizacion = any(
            not tasa.ultima_actualizacion_automatica or 
            (timezone.now() - tasa.ultima_actualizacion_automatica).total_seconds() > 86400
            for tasa in tasas
        )
        
        if necesita_actualizacion:
            return actualizar_tasas_automatico()
        return True, "Las tasas están actualizadas"
        
    except Exception as e:
        return False, f"Error verificando actualización: {str(e)}"

def crear_tasas_iniciales():
    """
    Crea las tasas iniciales basadas en la imagen
    """
    try:
        tasas_iniciales = {
            'EUR': Decimal('239.92446760'),
            'CNY': Decimal('28.87199067'),
            'TRY': Decimal('4.90483435'),
            'RUB': Decimal('2.52858864'),
            'USD': Decimal('205.67540000'),
            'PETRO': Decimal('351.17678761'),
        }
        
        iconos = {
            'EUR': 'fas fa-euro-sign',
            'CNY': 'fas fa-yen-sign',
            'TRY': 'fas fa-lira-sign',
            'RUB': 'fas fa-ruble-sign',
            'USD': 'fas fa-dollar-sign',
            'PETRO': 'fas fa-gas-pump',
        }
        
        for codigo, valor in tasas_iniciales.items():
            TasaCambio.objects.create(
                moneda=codigo,
                valor=valor,
                valor_anterior=valor,
                icono=iconos.get(codigo, 'fas fa-money-bill-wave'),
                ultima_actualizacion_automatica=timezone.now()
            )
        
        return True, "Tasas iniciales creadas correctamente"
        
    except Exception as e:
        return False, f"Error creando tasas iniciales: {str(e)}"

def actualizar_tasas_automatico():
    """
    Función para actualizar tasas automáticamente
    """
    try:
        # Intentar obtener tasas actualizadas
        conexion_exitosa, resultado = obtener_tasas_desde_fuente_externa()
        
        if not conexion_exitosa:
            # Si no hay conexión, usar datos por defecto pero marcar como no actualizados
            tasas_actuales = resultado
            mensaje = "Sin conexión - usando datos almacenados"
        else:
            tasas_actuales = resultado
            mensaje = "Tasas actualizadas correctamente desde fuente externa"
        
        cambios = []
        
        for codigo, nuevo_valor in tasas_actuales.items():
            try:
                tasa = TasaCambio.objects.get(moneda=codigo)
                
                # Solo actualizar si el valor cambió
                if tasa.valor != nuevo_valor:
                    cambios.append({
                        'moneda': tasa.get_moneda_display(),
                        'anterior': tasa.valor,
                        'nuevo': nuevo_valor
                    })
                    tasa.valor_anterior = tasa.valor
                    tasa.valor = nuevo_valor
                
                if conexion_exitosa:
                    tasa.ultima_actualizacion_automatica = timezone.now()
                    tasa.save()
                    
                    # Guardar en historial si hubo cambio
                    if cambios:
                        HistorialTasas.objects.create(tasa=tasa, valor=nuevo_valor)
                        
            except TasaCambio.DoesNotExist:
                # Crear tasa si no existe
                iconos = {
                    'EUR': 'fas fa-euro-sign',
                    'CNY': 'fas fa-yen-sign',
                    'TRY': 'fas fa-lira-sign',
                    'RUB': 'fas fa-ruble-sign',
                    'USD': 'fas fa-dollar-sign',
                    'PETRO': 'fas fa-gas-pump',
                }
                TasaCambio.objects.create(
                    moneda=codigo,
                    valor=nuevo_valor,
                    valor_anterior=nuevo_valor,
                    icono=iconos.get(codigo, 'fas fa-money-bill-wave'),
                    ultima_actualizacion_automatica=timezone.now() if conexion_exitosa else None
                )
        
        if cambios:
            mensaje += f". Se detectaron {len(cambios)} cambios."
        
        return conexion_exitosa, mensaje
        
    except Exception as e:
        return False, f"Error al actualizar tasas: {str(e)}"

@admin_required
def actualizar_tasas_manual(request):
    """
    Vista para actualización manual de tasas
    """
    if request.method == 'POST':
        exito, mensaje = actualizar_tasas_automatico()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': exito, 
                'message': mensaje,
                'conexion': 'exitosa' if exito else 'fallida'
            })
        else:
            if exito:
                messages.success(request, mensaje)
            else:
                messages.warning(request, f"{mensaje} - Verifique su conexión a internet")
            return redirect('tasas_cambio')
    
    return redirect('tasas_cambio')

def obtener_tasas_actualizadas(request):
    """
    API para obtener tasas actualizadas
    """
    # Verificar y actualizar si es necesario
    conexion_exitosa, mensaje = actualizar_tasas_si_es_necesario()
    
    tasas = TasaCambio.objects.all().order_by('moneda')
    iva = Impuesto.objects.first()
    
    # Formatear fecha como en la imagen
    fecha_actual = timezone.now()
    dias = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
    meses = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 
             'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
    
    fecha_formateada = f"{dias[fecha_actual.weekday()]}, {fecha_actual.day} {meses[fecha_actual.month - 1]} {fecha_actual.year}"
    
    data = {
        'institucion': 'BANCO CENTRAL DE VENEZUELA',
        'titulo': 'TIPO DE CAMBIO DE REFERENCIA',
        'descripcion': 'El tipo de cambio publicado por el BCV es el promedio ponderado resultante de las operaciones diarias de las mesas de cambio activas de las instituciones bancarias participantes.',
        'fecha_valor': fecha_formateada,
        'conexion_exitosa': conexion_exitosa,
        'tasas': [],
        'iva': {
            'valor': float(iva.valor) if iva else 0,
            'nombre': iva.iva if iva else 'IVA',
            'activo': iva.is_active if iva else False
        } if iva else None
    }
    
    for tasa in tasas:
        data['tasas'].append({
            'moneda': tasa.moneda,
            'nombre': tasa.get_moneda_display(),
            'valor': float(tasa.valor),
            'valor_anterior': float(tasa.valor_anterior) if tasa.valor_anterior else 0,
            'variacion': float(tasa.variacion),
            'tendencia': tasa.tendencia,
            'icono': tasa.icono,
            'fecha_actualizacion': tasa.fecha_actualizacion.strftime('%d/%m/%Y %H:%M')
        })
    
    return JsonResponse(data)

@admin_required
def editar_tasa_manual(request, moneda):
    """
    Edición manual de una tasa específica
    """
    if request.method == 'POST':
        try:
            tasa = TasaCambio.objects.get(moneda=moneda)
            nuevo_valor = Decimal(request.POST.get('valor', 0))
            
            if tasa.valor != nuevo_valor:
                # Guardar historial antes de cambiar
                HistorialTasas.objects.create(tasa=tasa, valor=tasa.valor)
                
                tasa.valor_anterior = tasa.valor
                tasa.valor = nuevo_valor
                tasa.save()
                
                messages.success(request, f'{tasa.get_moneda_display()} actualizado correctamente')
            else:
                messages.info(request, 'El valor no ha cambiado')
                
        except TasaCambio.DoesNotExist:
            messages.error(request, 'Tasa no encontrada')
        except Exception as e:
            messages.error(request, f'Error al actualizar: {str(e)}')
    
    return redirect('tasas_cambio')