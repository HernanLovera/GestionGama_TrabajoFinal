"""
Catálogos que llegan por correo — Gestión Gama.

Revisa por IMAP la casilla de los catálogos: toma los correos no leídos de la
bandeja de entrada, los marca como leídos, reconoce al proveedor por el
remitente y, si el correo trae un catálogo (.xlsx o .csv), lo procesa como el
que se sube en la ventana del proveedor. Un catálogo rechazado, o que no se
pudo procesar por una falla del sistema, se le avisa al gerente.

Lo usan la tarea programada (cada 5 minutos) y el comando revisar_catalogos.
"""

import email
import imaplib
import logging
import os
from email import policy
from email.utils import parseaddr

from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile

from apps.comun.operaciones import operacion_realizada

from .models import Proveedor
from .tasks import avisar_rechazo_del_catalogo

registro = logging.getLogger(__name__)

# La llave del bloqueo: solo la tiene la revisión de los catálogos, así que no
# frena a ninguna otra tarea. Vence a los 30 minutos, por si una revisión se
# corta a la mitad sin liberarla.
BLOQUEO = "proveedores:revisando_catalogos"
VENCIMIENTO_DEL_BLOQUEO = 30 * 60

FORMATOS = (".xlsx", ".csv")
VARIOS_CATALOGOS = (
    "El correo tiene más de un catálogo adjunto (.xlsx o .csv): debe enviarse uno solo."
)
INESPERADO = "No se pudo procesar el catálogo por un error inesperado."


def adjuntos_del_correo(mensaje):
    """
    Los catálogos adjuntos del correo, como (nombre, contenido): las partes
    con un nombre de archivo .xlsx o .csv. Los demás adjuntos (un PDF, una
    imagen, el logo de la firma) no cuentan.
    """
    catalogos = []
    for parte in mensaje.walk():
        if parte.is_multipart():
            continue
        nombre = parte.get_filename()
        if nombre and os.path.splitext(nombre)[1].lower() in FORMATOS:
            catalogos.append((nombre, parte.get_payload(decode=True) or b""))
    return catalogos


def procesar_correo(contenido):
    """
    Procesa un correo: si es de un proveedor activo y trae un solo catálogo,
    lo carga; si trae más de uno o el catálogo se rechaza, se le avisa al
    gerente. Los correos de otros remitentes, de proveedores dados de baja o
    sin catálogo se ignoran.
    """
    mensaje = email.message_from_bytes(contenido, policy=policy.default)
    remitente = parseaddr(str(mensaje.get("From", "")))[1]
    proveedor = Proveedor.objects.filter(correo_proveedor__iexact=remitente, baja=False).first()
    if not remitente or proveedor is None:
        return
    catalogos = adjuntos_del_correo(mensaje)
    if not catalogos:
        return
    if len(catalogos) > 1:
        nombres = ", ".join(nombre for nombre, _ in catalogos)
        avisar_rechazo_del_catalogo(proveedor.nombre_proveedor, nombres, [VARIOS_CATALOGOS])
        return
    nombre, datos = catalogos[0]
    try:
        proveedor.cargar_catalogo(ContentFile(datos, name=nombre))
    except ValidationError as error:
        avisar_rechazo_del_catalogo(proveedor.nombre_proveedor, nombre, error.messages)
    except Exception as falla:
        # Una falla del sistema (la base, el disco): el catálogo no se cargó y
        # el gerente tiene que saberlo para pedirlo de nuevo.
        registro.exception("No se pudo procesar el catálogo %s de %s.", nombre, remitente)
        avisar_rechazo_del_catalogo(proveedor.nombre_proveedor, nombre, [INESPERADO])
        operacion_realizada.send_robust(
            sender=None,
            usuario=None,
            operacion="Actualización de catálogo",
            detalle=f"{proveedor.nombre_proveedor} ({nombre})",
            exito=False,
            error=str(falla),
        )


def revisar_catalogos():
    """
    Revisa la casilla de los catálogos y procesa los correos no leídos, en el
    orden en que llegaron. Devuelve cuántos correos se revisaron, o None si no
    se revisó: la casilla no está configurada, hay otra revisión en curso o no
    se pudo conectar (queda en el registro).
    """
    if not settings.CATALOGOS_IMAP_HOST:
        return None
    if not cache.add(BLOQUEO, True, VENCIMIENTO_DEL_BLOQUEO):
        return None
    try:
        return revisar_la_casilla()
    finally:
        cache.delete(BLOQUEO)


def revisar_la_casilla():
    try:
        casilla = imaplib.IMAP4_SSL(settings.CATALOGOS_IMAP_HOST, settings.CATALOGOS_IMAP_PUERTO)
        casilla.login(settings.CATALOGOS_IMAP_USUARIO, settings.CATALOGOS_IMAP_CONTRASENA)
        casilla.select("INBOX")
        _, encontrados = casilla.search(None, "UNSEEN")
    except (OSError, imaplib.IMAP4.error):
        registro.exception("No se pudo revisar la casilla de los catálogos.")
        return None
    revisados = 0
    try:
        for numero in encontrados[0].split():
            # Se lee sin marcarlo y se marca enseguida: un correo se toma una
            # sola vez, aunque su procesamiento falle.
            _, partes = casilla.fetch(numero, "(BODY.PEEK[])")
            casilla.store(numero, "+FLAGS", "\\Seen")
            revisados += 1
            contenido = next(p[1] for p in partes if isinstance(p, tuple))
            try:
                procesar_correo(contenido)
            except Exception:
                registro.exception("No se pudo procesar un correo de la casilla de los catálogos.")
    except (OSError, imaplib.IMAP4.error):
        # Se cortó la conexión a mitad de la revisión: los que quedan se toman
        # en la revisión siguiente.
        registro.exception("Se cortó la conexión con la casilla de los catálogos.")
    finally:
        try:
            casilla.logout()
        except (OSError, imaplib.IMAP4.error):
            registro.exception("No se pudo cerrar la sesión de la casilla de los catálogos.")
    return revisados
