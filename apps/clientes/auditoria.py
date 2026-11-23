"""
Las instancias de los logs de auditoría de clientes — Gestión Gama.

Cómo se ve un cliente en el antes y el después de un log, y el log de la
reserva que hace un cliente desde el enlace del correo, con el enlace como
afectado.
"""

from apps.auditoria.servicios import agregar_afectado, instancia, registrar_log


def del_cliente(cliente):
    """El cliente, leído de la base."""
    return {"cliente": instancia(type(cliente).objects.get(pk=cliente.pk))}


def registrar_nueva_reserva(reserva, enlace, antes):
    """
    Registra el log de la reserva que el cliente hizo con el enlace, del
    sistema: la reserva con sus items y el enlace como afectado (`antes`, como
    estaba al abrirlo), identificado por su cliente, su descuento y su código.
    Se llama dentro de la transacción de la reserva.
    """
    from apps.ventas.auditoria import de_la_reserva

    anterior, posterior = {}, de_la_reserva(reserva)
    agregar_afectado(
        anterior,
        posterior,
        "enlace",
        antes,
        instancia(type(enlace).objects.get(pk=enlace.pk)),
        ("cliente", "descuento", "codigo_enlace"),
    )
    registrar_log("Nueva reserva", None, anterior, posterior)
