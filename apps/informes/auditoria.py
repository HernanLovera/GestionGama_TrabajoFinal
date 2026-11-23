"""
Las instancias de los logs de auditoría de informes — Gestión Gama.

Cómo se ve un informe de ventas en el log de su generación: sus datos, sin las
ventas ni las reservas que incluye (cada una tiene su propio log).
"""

from apps.auditoria.servicios import instancia, registrar_log


def registrar_informe(informe):
    """
    Registra el log del informe generado: sin usuario, "Informe mensual
    generado", del sistema; con usuario, "Informe de ventas generado". Se
    llama dentro de la transacción de la generación.
    """
    operacion = (
        "Informe mensual generado" if informe.usuario_id is None else "Informe de ventas generado"
    )
    posterior = {"informe": instancia(type(informe).objects.get(pk=informe.pk))}
    registrar_log(operacion, informe.usuario, None, posterior)
