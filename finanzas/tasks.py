from celery import shared_task
from django.utils import timezone
from django.core.mail import send_mail
from datetime import timedelta
from .models import AlertaFiscal, FacturaFinanzas

@shared_task
def verificar_alertas_fiscales():
    """Verifica y envía recordatorios de alertas fiscales"""
    hoy = timezone.now().date()
    
    alertas_proximas = AlertaFiscal.objects.filter(
        fecha_vencimiento__lte=hoy + timedelta(days=3),
        completada=False,
        fecha_recordatorio__lte=hoy
    )
    
    for alerta in alertas_proximas:
        try:
            send_mail(
                f'[Dr. Cell] Recordatorio: {alerta.titulo}',
                f'La alerta fiscal "{alerta.titulo}" vence el {alerta.fecha_vencimiento}.\n\n'
                f'Descripción: {alerta.descripcion}\n\n'
                f'Por favor, tome las acciones necesarias.',
                'sistema@drcell.com',
                ['admin@drcell.com'],
                fail_silently=True,
            )
            print(f"Recordatorio enviado para: {alerta.titulo}")
        except Exception as e:
            print(f"Error enviando recordatorio: {str(e)}")

@shared_task
def verificar_facturas_vencidas():
    """Marca facturas vencidas automáticamente"""
    hoy = timezone.now().date()
    
    facturas_vencidas = FacturaFinanzas.objects.filter(
        fecha_vencimiento__lt=hoy,
        estado='PENDIENTE'
    )
    
    for factura in facturas_vencidas:
        factura.estado = 'VENCIDA'
        factura.save()
        print(f"Factura {factura.numero_factura} marcada como vencida")