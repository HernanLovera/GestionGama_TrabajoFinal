"""
Tareas en segundo plano del módulo de proveedores — Gestión Gama.

El correo al gerente cuando se rechaza un catálogo, la limpieza diaria de
los archivos temporales de los catálogos que se eligieron en una ventana y no
se confirmaron, y los correos de una consulta de disponibilidad a sus
proveedores, con el aviso al gerente de los que no salieron.
"""

import hashlib
import logging
import os
import secrets
import time

from celery import shared_task
from django.conf import settings
from django.core.mail import EmailMessage, get_connection, send_mail
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import es_gerente

# El registro va al log de la aplicación: la salida del worker puede no ser
# visible, y el log permite revisar después qué correos fallaron.
registro = logging.getLogger(__name__)


def carpeta_de_temporales():
    """La carpeta de los archivos temporales de los catálogos."""
    return os.path.join(settings.MEDIA_ROOT, "temporales")


@shared_task(name="apps.proveedores.tasks.enviar_correo_de_rechazo")
def enviar_correo_de_rechazo(nombre_proveedor, nombre_archivo, mensajes):
    """
    Le envía al gerente el correo de un catálogo rechazado, con los problemas.
    Si no hay un gerente activo o el correo falla, termina igual: el aviso del
    sistema ya se hizo.
    """
    gerente = next((u for u in Usuario.objects.all() if es_gerente(u)), None)
    if gerente is None:
        return
    lineas = []
    for mensaje in mensajes:
        # Después del total ("El catálogo tiene 3 problemas:"), un problema por renglón.
        lineas.append(f"- {mensaje}" if lineas and lineas[0].endswith(":") else mensaje)
    cuerpo = (
        f"No se pudo analizar el catálogo {nombre_archivo} del proveedor {nombre_proveedor}:\n\n"
        + "\n".join(lineas)
        + "\n\n-Gama"
    )
    try:
        send_mail(
            f"Catálogo rechazado: {nombre_proveedor}",
            cuerpo,
            None,
            [gerente.correo_usuario],
        )
    except Exception:
        registro.exception("No se pudo avisar al gerente del catálogo rechazado.")


@shared_task(name="apps.proveedores.tasks.limpiar_temporales")
def limpiar_temporales():
    """
    Borra los archivos temporales de más de un día: los de las ventanas que se
    cerraron sin aceptar ni cancelar. No toca los catálogos guardados.
    """
    carpeta = carpeta_de_temporales()
    if not os.path.isdir(carpeta):
        return
    limite = time.time() - 24 * 60 * 60  # un día
    for nombre in os.listdir(carpeta):
        ruta = os.path.join(carpeta, nombre)
        if os.path.isfile(ruta) and os.path.getmtime(ruta) < limite:
            os.remove(ruta)


def avisar_rechazo_del_catalogo(nombre_proveedor, nombre_archivo, mensajes, usuario=None):
    """
    Avisa al gerente que un catálogo se rechazó, con los problemas: una
    notificación del sistema solo para él y un correo, en segundo plano.
    `usuario` es quien subió el archivo (ninguno si llegó por correo).
    """
    operacion_realizada.send_robust(
        sender=None,
        usuario=usuario,
        operacion="Catálogo rechazado",
        detalle=f"{nombre_proveedor} ({nombre_archivo}): {' '.join(mensajes)}",
        exito=True,
        error=None,
        solo_gerente=True,
    )
    try:
        enviar_correo_de_rechazo.delay(nombre_proveedor, nombre_archivo, list(mensajes))
    except Exception:
        registro.exception("No se pudo pedir el correo del catálogo rechazado.")


@shared_task(name="apps.proveedores.tasks.enviar_correo_de_observaciones")
def enviar_correo_de_observaciones(nombre_proveedor, nombre_archivo, observaciones):
    """
    Le envía al gerente el correo de un catálogo cargado con observaciones: los
    productos que no se cargaron o quedaron sin código del sistema, con su
    motivo. Si no hay un gerente activo o el correo falla, termina igual: el
    aviso del sistema ya se hizo.
    """
    gerente = next((u for u in Usuario.objects.all() if es_gerente(u)), None)
    if gerente is None:
        return
    cuerpo = (
        f"El catálogo {nombre_archivo} del proveedor {nombre_proveedor} se cargó con "
        "observaciones:\n\n"
        + "\n".join(f"- {observacion}" for observacion in observaciones)
        + "\n\n-Gama"
    )
    try:
        send_mail(
            f"Observaciones del catálogo de {nombre_proveedor}",
            cuerpo,
            None,
            [gerente.correo_usuario],
        )
    except Exception:
        registro.exception("No se pudo avisar al gerente de las observaciones del catálogo.")


def avisar_observaciones_del_catalogo(
    nombre_proveedor, nombre_archivo, observaciones, usuario=None
):
    """
    Avisa al gerente las observaciones de un catálogo cargado: una notificación
    del sistema solo para él y un correo, en segundo plano. `usuario` es quien
    subió el archivo (ninguno si llegó por correo).
    """
    operacion_realizada.send_robust(
        sender=None,
        usuario=usuario,
        operacion="Catálogo con observaciones",
        detalle=f"{nombre_proveedor} ({nombre_archivo}): {' '.join(observaciones)}",
        exito=True,
        error=None,
        solo_gerente=True,
    )
    try:
        enviar_correo_de_observaciones.delay(nombre_proveedor, nombre_archivo, list(observaciones))
    except Exception:
        registro.exception("No se pudo pedir el correo de las observaciones del catálogo.")


@shared_task(name="apps.proveedores.tasks.revisar_catalogos_por_correo")
def revisar_catalogos_por_correo():
    """
    Revisa la casilla de los catálogos (cada 5 minutos, programada en
    CELERY_BEAT_SCHEDULE) y procesa los catálogos que mandaron los proveedores.
    """
    # Se importa acá: la revisión usa el aviso del rechazo de este mismo módulo.
    from .buzon import revisar_catalogos

    revisar_catalogos()


@shared_task(name="apps.proveedores.tasks.enviar_correos_de_consulta")
def enviar_correos_de_consulta(id_consulta):
    """
    Manda el correo de la consulta a cada proveedor, por una sola conexión al
    servidor de correo. Para cada uno genera el código de su enlace, guarda
    solo su huella y manda el correo; si sale, marca la respuesta como
    enviada. El código no se guarda ni se registra en ningún otro lado.

    Si alguno no sale, avisa al gerente; si no sale ninguno (tampoco si no se
    pudo conectar al servidor de correo), la consulta pasa a errónea. No se
    reintenta.
    """
    # Se importa acá: el modelo pide esta tarea al registrar la consulta.
    from .models import Consulta

    consulta = Consulta.objects.get(pk=id_consulta)
    respuestas = list(
        consulta.respuestas.select_related("proveedor").order_by(
            "proveedor__nombre_proveedor", "pk"
        )
    )
    # Los productos y las cantidades son los mismos en todas las respuestas.
    items = respuestas[0].items.select_related("producto").order_by("pk")
    productos = "\n".join(
        f"- {item.producto.nombre} ({item.producto.cod_producto}): {item.cant_solicitada}"
        for item in items
    )
    vence = timezone.localtime(consulta.fecha_hora_expiracion)
    direccion = settings.URL_DEL_SISTEMA.rstrip("/")

    conexion = get_connection()
    try:
        conexion.open()
        conectado = True
    except Exception:
        registro.exception("No se pudo conectar al servidor de correo (%s).", consulta.cod_consulta)
        conectado = False

    # La automática no tiene mensaje: dice que Gama necesita reponer el producto.
    presentacion = (
        "Gama necesita reponer el siguiente producto:"
        if consulta.es_automatica
        else f"{consulta.mensaje}\n\nProductos consultados:"
    )
    no_enviados = []
    for respuesta in respuestas:
        proveedor = respuesta.proveedor
        codigo = secrets.token_urlsafe(32)
        respuesta.codigo_enlace = hashlib.sha256(codigo.encode()).hexdigest()
        respuesta.save(update_fields=["codigo_enlace"])
        cuerpo = (
            f"Hola {proveedor.nombre_proveedor}:\n\n{presentacion}\n{productos}\n\n"
            "Podés responder la consulta desde este enlace, de uso único y válido hasta el "
            f"{vence:%d/%m/%Y} a las {vence:%H:%M}:\n"
            f"{direccion}/proveedores/responder/{codigo}/\n\n-Gama"
        )
        correo = EmailMessage(
            f"Consulta de disponibilidad {consulta.cod_consulta}",
            cuerpo,
            None,
            [proveedor.correo_proveedor],
            connection=conexion,
        )
        try:
            if not conectado:
                raise ConnectionError("sin conexión al servidor de correo")
            correo.send()
        except Exception:
            registro.exception(
                "No se pudo enviar la consulta %s a %s.",
                consulta.cod_consulta,
                proveedor.correo_proveedor,
            )
            no_enviados.append(proveedor)
        else:
            respuesta.enviado = True
            respuesta.save(update_fields=["enviado"])
    try:
        conexion.close()
    except Exception:
        registro.exception("No se pudo cerrar la conexión al servidor de correo.")

    if no_enviados:
        if len(no_enviados) == len(respuestas):
            consulta.estado = Consulta.Estado.ERRONEA
            consulta.save(update_fields=["estado"])
        avisar_correos_no_enviados(consulta, no_enviados)


def avisar_correos_no_enviados(consulta, proveedores):
    """
    Avisa al gerente a qué proveedores no les llegó el correo de la consulta (o
    que no le llegó a ninguno y la consulta pasó a errónea): una notificación
    del sistema solo para él y un correo. Si no hay un gerente activo o el
    correo también falla, el aviso del sistema queda igual.
    """
    if consulta.estado == consulta.Estado.ERRONEA:
        aviso = (
            "No se pudo enviar el correo a ningún proveedor: la consulta "
            f"{consulta.cod_consulta} pasó a errónea."
        )
    else:
        nombres = ", ".join(proveedor.nombre_proveedor for proveedor in proveedores)
        aviso = f"No se pudo enviar el correo de la consulta {consulta.cod_consulta} a: {nombres}."
    operacion_realizada.send_robust(
        sender=None,
        usuario=None,
        operacion="Correos de consulta no enviados",
        detalle=aviso,
        exito=True,
        error=None,
        solo_gerente=True,
    )
    gerente = next((u for u in Usuario.objects.all() if es_gerente(u)), None)
    if gerente is None:
        return
    try:
        send_mail(
            f"Correos no enviados: {consulta.cod_consulta}",
            f"{aviso}\n\n-Gama",
            None,
            [gerente.correo_usuario],
        )
    except Exception:
        registro.exception("No se pudo avisar al gerente de los correos no enviados.")


@shared_task(name="apps.proveedores.tasks.cerrar_consultas_vencidas")
def cerrar_consultas_vencidas():
    """
    Cierra las consultas de disponibilidad que pasaron las 48 horas sin todas
    las respuestas (cada hora, programada en CELERY_BEAT_SCHEDULE).
    """
    # Se importa acá: el modelo pide las tareas de este módulo.
    from .models import Consulta

    Consulta.cerrar_vencidas()


@shared_task(name="apps.proveedores.tasks.enviar_correo_de_respuestas")
def enviar_correo_de_respuestas(id_consulta):
    """
    Le avisa por correo a quien hizo la consulta (a una automática, al
    gerente) que sus respuestas están listas: cuántos respondieron y la mejor
    oferta, o que ningún proveedor tiene los productos; y, si hubo, a qué
    proveedores no se les pudo enviar el correo de la consulta. Si falla, queda
    en el registro, sin reintentos.
    """
    # Se importan acá: el modelo pide esta tarea, y el formato del importe es
    # el de la pantalla del gráfico.
    from .models import Consulta
    from .views.grafico import pesos

    consulta = Consulta.objects.select_related("usuario").get(pk=id_consulta)
    destinatario = consulta.usuario or next(
        (usuario for usuario in Usuario.objects.all() if es_gerente(usuario)), None
    )
    if destinatario is None:
        return
    analisis = consulta.analisis()
    if analisis["ofertas"]:
        mejor = analisis["ofertas"][0]
        cuerpo = (
            f"Las respuestas de la consulta {consulta.cod_consulta} están listas: respondieron "
            f"{analisis['respondieron']} de {analisis['consultados']} proveedores. La mejor oferta "
            f"es de {mejor['proveedor'].nombre_proveedor} ({pesos(mejor['total'])}, "
            f"{mejor['disponibles']} de {mejor['cantidad_productos']} productos disponibles). "
            "Podés ver el análisis en la pestaña de consultas de disponibilidad."
        )
    else:
        cuerpo = (
            f"Las respuestas de la consulta {consulta.cod_consulta} están listas: ningún "
            "proveedor tiene los productos disponibles."
        )
    if analisis["no_enviados"]:
        nombres = ", ".join(proveedor.nombre_proveedor for proveedor in analisis["no_enviados"])
        cuerpo += f"\n\nNo se les pudo enviar el correo de la consulta: {nombres}."
    try:
        send_mail(
            f"Respuestas de la consulta {consulta.cod_consulta}",
            f"{cuerpo}\n\n-Gama",
            None,
            [destinatario.correo_usuario],
        )
    except Exception:
        registro.exception(
            "No se pudo enviar el correo de las respuestas de la consulta %s.",
            consulta.cod_consulta,
        )
