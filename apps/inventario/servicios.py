"""
Servicios del módulo de Inventario — Gestión Gama.

Reúne lo que inventario ofrece a otros módulos (y a sus propias pantallas) para
que no tengan que usar sus vistas: una vista no debería importar de otra.
"""

from django.urls import reverse

from apps.usuarios.servicios import tiene_permiso


def solicitar_carga_de_lotes(request, producto, propuesta=None, al_terminar=None):
    """
    Solicita que se carguen en lotes las unidades de un producto expirable
    que todavía no lo están.

    La usan la pantalla de fraccionar (con la propuesta de lotes del
    fraccionado) y el alta del descuento por expiración de un producto con
    stock. No depende de que el producto tenga descuento.

    Recibe: el pedido de la pantalla (lo que necesita la ventana se guarda en
    su sesión), el producto, la propuesta de lotes como pares (fecha de
    vencimiento, cantidad) y la dirección que sigue al confirmar la carga (sin
    ella, la pantalla se recarga).
    Devuelve: la dirección de la ventana de la propuesta, si la propuesta tiene
    lotes; si no, la de la carga automática de los lotes del producto. None si
    no corresponde: el usuario no tiene el permiso de cargar lotes, el producto
    no es expirable o está dado de baja, o no tiene unidades por cargar.
    """
    if not tiene_permiso(request.user, "inventario.cargar_lotes"):
        return None
    if not producto.es_expirable or producto.baja or producto.unidades_por_cargar() <= 0:
        return None
    clave = f"lotes_{producto.pk}"
    if propuesta:
        request.session[clave] = {
            "al_terminar": al_terminar,
            "propuesta": [
                {"cantidad": str(cantidad), "fecha": fecha.isoformat()}
                for fecha, cantidad in propuesta
            ],
        }
        return reverse("inventario:propuesta_lotes", args=[producto.pk])
    request.session[clave] = {"al_terminar": al_terminar}
    return reverse("inventario:cargar_lotes", args=[producto.pk])
