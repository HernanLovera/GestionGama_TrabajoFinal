"""
Servicios que el módulo de proveedores ofrece a otros módulos.

Son los puntos de contacto acordados con inventario (ver
docs/Inventario/pruebas/Dependencias_externas_inventario.md): si un producto
está en una consulta de disponibilidad pendiente y la reposición automática.
"""

import logging

registro = logging.getLogger(__name__)


def producto_en_consulta_pendiente(producto):
    """
    Indica si un producto empaquetado participa de alguna consulta de
    disponibilidad pendiente (DEP-02).

    Lo usa inventario antes de dar de baja un producto: no se puede dar de baja
    un producto que forma parte de una consulta de disponibilidad pendiente
    (CU-03 paso 4, DSD CO-05, CO-06). Solo recibe productos empaquetados, porque
    a los proveedores no se les consultan productos fraccionados (D-51).

    Recibe: el producto empaquetado.
    Devuelve: True si es un item de alguna consulta con estado Pendiente (una
    vencida cuenta hasta que se la cierre) o Respondida (todavía puede terminar
    en un pedido); si no, False. Una consulta finalizada o errónea no cuenta.
    """
    # Se importa acá: el modelo de proveedores usa el de inventario, que usa
    # esta función.
    from .models import Consulta, ItemConsulta

    return ItemConsulta.objects.filter(
        producto=producto,
        respuesta__consulta__estado__in=[Consulta.Estado.PENDIENTE, Consulta.Estado.RESPONDIDA],
    ).exists()


def iniciar_reposicion_automatica(producto):
    """
    Inicia la consulta de disponibilidad automática a los proveedores para
    reponer un producto empaquetado cuyo stock quedó por debajo de su umbral
    mínimo (DEP-05; RF-03, CU-35).

    Lo usa inventario al fraccionar (CU-25, D-41). Las condiciones propias de la
    reposición son responsabilidad de proveedores (D-53):
    - no se inicia si ya existe una consulta automática pendiente para el
      producto (CU-35, secuencia alternativa 2);
    - no se inicia si ya existe un pedido de mercancía pendiente del mismo
      producto (CU-35, precondición; dato del módulo de pedidos);
    - la cantidad consultada es la cantidad de reposición del producto
      (CU-35 paso 3).

    Recibe: el producto empaquetado.
    Devuelve: nada.
    """
    from apps.comun.operaciones import operacion_realizada

    from .models import Consulta

    # Corre aparte de la operación que bajó el stock: si falla, esa operación
    # queda hecha, la falla queda en el registro del servidor y se anuncia.
    try:
        Consulta.consulta_automatica(producto)
    except Exception as falla:
        registro.exception("No se pudo iniciar la reposición de %s.", producto.cod_producto)
        operacion_realizada.send_robust(
            sender=None,
            usuario=None,
            operacion="Reposición automática",
            detalle=f"{producto.nombre} ({producto.cod_producto})",
            exito=False,
            error=str(falla),
        )
