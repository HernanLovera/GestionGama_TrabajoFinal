"""
Anuncio de las operaciones del sistema — Gestión Gama.

El sistema debe avisarle al usuario si cada operación que realiza (dar de alta
una marca, dar de baja una categoría, etc.) se completó o no. Para que ningún
módulo tenga que conocer al de notificaciones, cada operación solo "anuncia" su
resultado en la señal operacion_realizada. El módulo de notificaciones, cuando
exista, escuchará esa señal y decidirá a quién avisar y qué decirle.

Una señal de Django funciona como un canal de anuncios: quien la envía no sabe
quién la escucha, y si nadie la escucha, el anuncio simplemente se pierde.

Además, cada operación que se realiza deja su log de auditoría, guardado en su
misma transacción: si el log no se puede guardar, la operación se deshace.
"""

import logging

from django.core.exceptions import ValidationError
from django.db import transaction
from django.dispatch import Signal

from apps.auditoria.servicios import registrar_log

logger = logging.getLogger(__name__)

# Se anuncia al terminar cada operación del sistema. Datos del anuncio:
#   usuario    quien la realizó
#   operacion  nombre de la operación, por ejemplo "Alta de marca"
#   detalle    sobre qué se realizó, por ejemplo el nombre de la marca
#   exito      True si se realizó; False si falló de forma inesperada
#   error      descripción de la falla, o None si se realizó
operacion_realizada = Signal()


def ejecutar_operacion(
    usuario,
    operacion,
    detalle,
    funcion,
    *args,
    detalle_falla=None,
    antes=None,
    despues=None,
    **kwargs,
):
    """
    Ejecuta `funcion(*args, **kwargs)` (la operación en sí) y anuncia cómo
    terminó. Distingue tres casos:

    - Datos inválidos (ValidationError): no se anuncia, porque no es una
      falla sino un rechazo normal (el usuario corrige y vuelve a intentar).
      El error sigue hacia quien llamó, para mostrarlo.
    - Falla inesperada (cualquier otro error, por ejemplo la base de datos no
      responde): se registra en el log, se anuncia como no realizada y el
      error sigue hacia quien llamó.
    - Éxito: se anuncia como realizada y se devuelve el resultado.

    Si la falla necesita otro detalle (por ejemplo, porque el del éxito dice
    lo que se cambió), se indica en `detalle_falla`; si no, se usa `detalle`.

    La operación y su log de auditoría se guardan en una misma transacción: si
    el log falla, la operación se deshace y se anuncia como no realizada. Las
    instancias del log las indica quien llama: `antes()` da la anterior, antes
    de la operación, y `despues(resultado)` la posterior; sin ellas, el log
    queda sin instancias.

    Se usa send_robust y no send: si quien escucha falla (por ejemplo, el
    módulo de notificaciones), su error se descarta y la operación no se ve
    afectada.
    """
    rechazo = None
    try:
        with transaction.atomic():
            anterior = antes() if antes else None
            try:
                resultado = funcion(*args, **kwargs)
            except ValidationError as error:
                # Un rechazo no deshace lo que la operación haya dejado guardado
                # a propósito antes de rechazarse (por ejemplo, la orden de pago
                # que vence): sale de la transacción sin deshacerla, y sin log.
                rechazo = error
            else:
                posterior = despues(resultado) if despues else None
                registrar_log(operacion, usuario, anterior, posterior)
    except Exception as falla:
        logger.exception("Falló la operación %s (%s).", operacion, detalle)
        operacion_realizada.send_robust(
            sender=None,
            usuario=usuario,
            operacion=operacion,
            detalle=detalle if detalle_falla is None else detalle_falla,
            exito=False,
            error=str(falla),
        )
        raise
    if rechazo is not None:
        raise rechazo
    operacion_realizada.send_robust(
        sender=None,
        usuario=usuario,
        operacion=operacion,
        detalle=detalle,
        exito=True,
        error=None,
    )
    return resultado
