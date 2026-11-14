"""
Servicios que el módulo de proveedores ofrece a otros módulos.

Por ahora solo declara los puntos de contacto acordados: el módulo de
proveedores todavía no está implementado (CU-27 a CU-41), así que cada función
lanza NotImplementedError. Ver docs/pruebas/Dependencias_externas_inventario.md.

La excepción es producto_en_consulta_pendiente, provisoria: mientras el módulo
no exista, no puede haber consultas registradas, así que responde que el
producto no participa de ninguna. Así la baja de un producto funciona en el
sistema real.
"""


def producto_en_consulta_pendiente(producto):
    """
    Indica si un producto empaquetado participa de alguna consulta de
    disponibilidad pendiente (DEP-02).

    Lo usa inventario antes de dar de baja un producto: no se puede dar de baja
    un producto que forma parte de una consulta de disponibilidad pendiente
    (CU-03 paso 4, DSD CO-05, CO-06). Solo recibe productos empaquetados, porque
    a los proveedores no se les consultan productos fraccionados (D-51).

    Recibe: el producto empaquetado.
    Devuelve: True si participa de alguna consulta pendiente; si no, False.

    Provisorio hasta implementar el módulo de proveedores: devuelve siempre
    False, porque todavía no hay consultas registradas.
    """
    return False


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
    raise NotImplementedError("Módulo de proveedores no implementado (DEP-05).")
