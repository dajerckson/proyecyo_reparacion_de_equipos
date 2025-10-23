from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.core.serializers import serialize
from django.conf import settings
import json
from datetime import datetime, timedelta
import pytz

from .models import Evento
from .forms import EventoForm

@login_required
def calendario_view(request):
    """Vista principal del calendario"""
    return render(request, 'calendario/calendario.html')

@login_required
@require_http_methods(["GET"])
def obtener_eventos(request):
    """Obtener eventos en formato JSON para FullCalendar"""
    try:
        start_str = request.GET.get('start')
        end_str = request.GET.get('end')
        
        # Convertir fechas a timezone aware
        start = timezone.make_aware(datetime.fromisoformat(start_str[:-6])) if start_str else None
        end = timezone.make_aware(datetime.fromisoformat(end_str[:-6])) if end_str else None
        
        eventos = Evento.objects.filter(usuario=request.user)
        
        if start and end:
            eventos = eventos.filter(
                fecha_inicio__gte=start,
                fecha_fin__lte=end
            )
        
        eventos_data = []
        for evento in eventos:
            eventos_data.append({
                'id': evento.id,
                'title': evento.nombre,
                'start': evento.fecha_inicio.isoformat(),
                'end': evento.fecha_fin.isoformat(),
                'description': evento.descripcion,
                'recurrence': evento.recurrencia,
                'image': evento.imagen.url if evento.imagen else None,
                'comments': evento.comentarios,
                'className': f'evento-{evento.recurrencia}',
                'extendedProps': {
                    'descripcion': evento.descripcion,
                    'comentarios': evento.comentarios,
                    'imagen': evento.imagen.url if evento.imagen else None,
                    'recurrence': evento.recurrencia,
                }
            })
        
        return JsonResponse(eventos_data, safe=False)
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
@require_http_methods(["POST"])
def crear_evento(request):
    """Crear un nuevo evento"""
    try:
        form = EventoForm(request.POST, request.FILES)
        
        if form.is_valid():
            evento = form.save(commit=False)
            evento.usuario = request.user
            evento.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Evento creado exitosamente',
                'evento': evento.to_dict()
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            }, status=400)
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@login_required
@require_http_methods(["PUT"])
def actualizar_evento(request, evento_id):
    """Actualizar un evento existente"""
    try:
        evento = get_object_or_404(Evento, id=evento_id, usuario=request.user)
        
        data = json.loads(request.body)
        form = EventoForm(data, request.FILES, instance=evento)
        
        if form.is_valid():
            evento = form.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Evento actualizado exitosamente',
                'evento': evento.to_dict()
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            }, status=400)
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@login_required
@require_http_methods(["DELETE"])
def eliminar_evento(request, evento_id):
    """Eliminar un evento"""
    try:
        evento = get_object_or_404(Evento, id=evento_id, usuario=request.user)
        
        evento.delete()
        
        return JsonResponse({
            'success': True,
            'message': 'Evento eliminado exitosamente'
        })
    
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@login_required
def verificar_hora_sistema(request):
    """Verificar si la hora del sistema es correcta"""
    try:
        hora_servidor = timezone.now()
        hora_cliente_str = request.GET.get('hora_cliente')
        
        if hora_cliente_str:
            hora_cliente = datetime.fromisoformat(hora_cliente_str.replace('Z', '+00:00'))
            hora_cliente = timezone.make_aware(hora_cliente)
            
            diferencia = abs((hora_cliente - hora_servidor).total_seconds())
            
            # Si la diferencia es mayor a 5 minutos, mostrar alerta
            if diferencia > 300:  # 5 minutos en segundos
                return JsonResponse({
                    'hora_correcta': False,
                    'hora_servidor': hora_servidor.isoformat(),
                    'diferencia_segundos': diferencia,
                    'mensaje': 'La hora de tu sistema no está sincronizada correctamente.'
                })
        
        return JsonResponse({
            'hora_correcta': True,
            'hora_servidor': hora_servidor.isoformat()
        })
    
    except Exception as e:
        return JsonResponse({
            'hora_correcta': True,  # En caso de error, no bloquear la aplicación
            'error': str(e)
        })