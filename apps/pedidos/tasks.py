"""
Tareas en segundo plano del módulo de pedidos — Gestión Gama.

El pedido automático de la reposición: cuando una consulta automática se
cierra con ofertas, el sistema le pide a la mejor.
"""

import logging

from celery import shared_task
from django.core.exceptions import ValidationError

from apps.comun.operaciones import operacion_realizada

# El registro va al log de la aplicación: la salida del worker puede no ser
# visible, y el log permite revisar después qué pedidos fallaron.
registro = logging.getLogger(__name__)


@shared_task(name="apps.pedidos.tasks.realizar_pedido_automatico")
def realizar_pedido_automatico(id_consulta):
    """
    Le pide al proveedor de la mejor oferta de la consulta automática lo que
    ofreció, al precio que respondió, sin usuario (el pedido queda automático),
    y lo anuncia a todos. Si el correo no sale, no queda el pedido, la consulta
    sigue respondida (se puede pedir a mano desde el análisis) y se anuncia la
    falla. Si la consulta ya no está respondida (un usuario pidió a mano antes),
    no hace nada.
    """
    # Se importan acá: proveedores pide esta tarea al cerrar la consulta.
    from apps.proveedores.models import Consulta

    from .models import Pedido

    consulta = Consulta.objects.get(pk=id_consulta)
    ofertas = consulta.analisis()["ofertas"]
    if not ofertas:
        return
    mejor = ofertas[0]
    proveedor = mejor["proveedor"]
    productos = ", ".join(
        f"{item.producto.nombre} ({item.producto.cod_producto}), {item.cant_solicitada} "
        f"{'unidad' if item.cant_solicitada == 1 else 'unidades'}"
        for item in mejor["productos"]
        if item.hay_disponible
    )
    try:
        pedido = Pedido.realizar_desde_consulta(None, mejor["respuesta"], [])
    except ValidationError:
        # Un usuario ya pidió a mano: la consulta ya no está respondida.
        return
    except Exception as falla:
        registro.exception("No se pudo realizar el pedido automático (%s).", consulta.cod_consulta)
        operacion_realizada.send_robust(
            sender=None,
            usuario=None,
            operacion="Pedido de reposición automática",
            detalle=(
                f"No se pudo enviar el correo a {proveedor.nombre_proveedor}: realice el pedido "
                f"desde la consulta {consulta.cod_consulta}."
            ),
            exito=False,
            error=str(falla),
        )
        return
    operacion_realizada.send_robust(
        sender=None,
        usuario=None,
        operacion="Pedido de reposición automática",
        detalle=(
            f"{pedido.cod_pedido} a {proveedor.nombre_proveedor}: {productos} "
            f"(consulta {consulta.cod_consulta})"
        ),
        exito=True,
        error=None,
    )
