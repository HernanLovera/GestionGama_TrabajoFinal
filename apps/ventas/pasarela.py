"""
Pasarela de pago (Mercado Pago) — Gestión Gama.

La pasarela avisa el resultado de cada pago llamando al webhook del sistema.
Como esa dirección no puede pedir una sesión, cada aviso viene firmado con una
clave secreta que conocen solo la pasarela y el sistema (MERCADOPAGO_WEBHOOK_SECRET):
un aviso sin la firma correcta no se acepta.

Por ahora la pasarela es simulada: los botones de la simulación firman sus
avisos con la misma clave. Con el Mercado Pago real, la firma la hace Mercado
Pago con su propio formato, y estas funciones se adaptan.
"""

import hmac
from hashlib import sha256

from django.conf import settings


def firmar_aviso(cuerpo):
    """La firma del cuerpo del aviso: HMAC-SHA256 con la clave secreta, en hexadecimal."""
    return hmac.new(settings.MERCADOPAGO_WEBHOOK_SECRET.encode(), cuerpo, sha256).hexdigest()


def firma_valida(cuerpo, firma):
    """
    Indica si la firma corresponde al cuerpo. Sin una clave secreta configurada
    ningún aviso es válido: si no, cualquiera podría firmar con la clave vacía.
    """
    if not settings.MERCADOPAGO_WEBHOOK_SECRET:
        return False
    # En tiempo constante, para no dar pistas de cuántos caracteres coinciden.
    return hmac.compare_digest(firmar_aviso(cuerpo).encode(), (firma or "").encode())
