from django import template

register = template.Library()

@register.filter
def sum_attr(queryset, attr_name):
    return sum(getattr(obj, attr_name, 0) for obj in queryset)

@register.filter
def formato_moneda(value):
    try:
        return f"${float(value):,.2f}"
    except (ValueError, TypeError):
        return f"${0:,.2f}"

@register.filter
def porcentaje(value):
    try:
        return f"{float(value):.1f}%"
    except (ValueError, TypeError):
        return "0.0%"

@register.filter
def dias_restantes(fecha):
    from datetime import date
    if fecha:
        delta = fecha - date.today()
        return delta.days
    return 0

@register.filter
def filter_estado(queryset, estado):
    return queryset.filter(estado=estado)