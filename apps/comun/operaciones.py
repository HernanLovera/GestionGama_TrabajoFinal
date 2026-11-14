"""
Anuncio de las operaciones del sistema — Gestión Gama.

El sistema debe avisarle al usuario si cada operación que realiza (dar de alta
una marca, dar de baja una categoría, etc.) se completó o no. Para que ningún
módulo tenga que conocer al de notificaciones, cada operación solo "anuncia" su
resultado en la señal operacion_realizada. El módulo de notificaciones, cuando
exista, escuchará esa señal y decidirá a quién avisar y qué decirle.

Una señal de Django funciona como un canal de anuncios: quien la envía no sabe
quién la escucha, y si nadie la escucha, el anuncio simplemente se pierde.
"""

import logging

from django.core.exceptions import ValidationError
from django.dispatch import Signal

logger = logging.getLogger(__name__)

# Se anuncia al terminar cada operación del sistema. Datos del anuncio:
#   usuario    quien la realizó
#   operacion  nombre de la operación, por ejemplo "Alta de marca"
#   detalle    sobre qué se realizó, por ejemplo el nombre de la marca
#   exito      True si se realizó; False si falló de forma inesperada
#   error      descripción de la falla, o None si se realizó
operacion_realizada = Signal()


def ejecutar_operacion(usuario, operacion, detalle, funcion, *args, detalle_falla=None, **kwargs):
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

    Se usa send_robust y no send: si quien escucha falla (por ejemplo, el
    módulo de notificaciones), su error se descarta y la operación no se ve
    afectada.
    """
    try:
        resultado = funcion(*args, **kwargs)
    except ValidationError:
        raise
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
    operacion_realizada.send_robust(
        sender=None,
        usuario=usuario,
        operacion=operacion,
        detalle=detalle,
        exito=True,
        error=None,
    )
    return resultado
