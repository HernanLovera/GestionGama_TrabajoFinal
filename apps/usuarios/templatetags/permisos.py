"""
Filtros de plantilla sobre permisos — Gestión Gama.

Las plantillas de Django no pueden llamar a una función con argumentos, así
que para preguntar si el usuario tiene un permiso se usa un filtro:

    {% load permisos %}
    {% if user|tiene_permiso:"inventario.ver_inventario" %} … {% endif %}
"""

from django import template

from apps.usuarios import servicios

register = template.Library()


@register.filter(name="tiene_permiso")
def tiene_permiso(usuario, permiso):
    """Indica si el usuario tiene el permiso (la misma consulta que usan las vistas)."""
    return servicios.tiene_permiso(usuario, permiso)
