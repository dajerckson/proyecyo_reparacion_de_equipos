from django import template

register = template.Library()

@register.filter
def sum_attr(queryset, attr_name):
    """Suma el atributo especificado de todos los objetos en el queryset"""
    return sum(getattr(obj, attr_name, 0) for obj in queryset)

@register.filter
def formato_moneda(value):
    """Formatea un número como moneda"""
    try:
        return f"${float(value):,.2f}"
    except (ValueError, TypeError):
        return f"${0:,.2f}"

@register.filter
def porcentaje(value):
    """Formatea un número como porcentaje"""
    try:
        return f"{float(value):.1f}%"
    except (ValueError, TypeError):
        return "0.0%"

@register.filter
def dias_restantes(fecha):
    """Calcula días restantes hasta una fecha"""
    from datetime import date
    if fecha:
        delta = fecha - date.today()
        return delta.days
    return None