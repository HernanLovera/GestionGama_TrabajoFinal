import logging
import os
import secrets
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models.functions import Lower
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion, operacion_realizada
from apps.pedidos.servicios import pedidos_pendientes_del_proveedor
from apps.usuarios.servicios import tiene_permiso

from ..auditoria import del_proveedor
from ..buzon import revisar_catalogos
from ..catalogo import leer_catalogo
from ..forms import (
    SAL_DEL_TEMPORAL,
    ColumnasCatalogoForm,
    ConfirmacionContrasenaForm,
    EdicionCatalogoForm,
    FiltroProveedoresForm,
    ProveedorAltaForm,
    ProveedorModificacionForm,
)
from ..models import (
    ArchivoExcel,
    CatalogoPrecios,
    Consulta,
    Proveedor,
    RespuestaProveedor,
    detalle_de_la_edicion,
)
from ..tasks import avisar_rechazo_del_catalogo
from .grafico import pesos

PROVEEDORES_POR_PAGINA = 15
PLANTILLA_COMPLETA = "proveedores/proveedores.html"
# Lo que se devuelve al buscar sin recargar: la tabla y el contador del
# encabezado, que está fuera de la tabla y también cambia.
PLANTILLA_FILTRADO = "proveedores/partials/_respuesta_filtrado.html"
PLANTILLA_SIN_ACCESO = "sin_acceso.html"
PLANTILLA_FORMULARIO = "proveedores/partials/_modal_proveedor.html"
# La confirmación es la misma ventana que usa inventario.
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"
PLANTILLA_AVISO = "partials/_modal_aviso.html"
PLANTILLA_CATALOGO = "proveedores/partials/_modal_catalogo.html"
PLANTILLA_COLUMNAS = "proveedores/partials/_modal_columnas_catalogo.html"
PLANTILLA_EDITAR_CATALOGO = "proveedores/partials/_modal_editar_catalogo.html"
PLANTILLA_PENDIENTES = "proveedores/partials/_modal_pendientes_proveedor.html"

registro = logging.getLogger(__name__)


@login_required
def proveedores(request):
    """
    Muestra la pantalla de proveedores con todos los proveedores, los activos y
    los dados de baja, ordenados por nombre, buscados por nombre y paginados.

    Si la petición viene de HTMX (el usuario buscó o pasó de página), devuelve
    solo la tabla y el contador.

    Sin el permiso de ver los proveedores, muestra que no tiene acceso.
    """
    if not tiene_permiso(request.user, "proveedores.ver_proveedores"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los proveedores"})

    filtros = FiltroProveedoresForm(request.GET).filtros()

    consulta = Proveedor.objects.all()
    if filtros["q"]:
        consulta = consulta.filter(nombre_proveedor__icontains=filtros["q"])
    consulta = consulta.order_by("nombre_proveedor", "pk")

    total_resultados = consulta.count()

    paginador = Paginator(consulta, PROVEEDORES_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    # Los enlaces de las páginas conservan la búsqueda validada, sin la página.
    parametros = {campo: valor for campo, valor in filtros.items() if valor}

    contexto = {
        "proveedores": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "querystring": urlencode(parametros),
    }

    if request.htmx:
        return render(request, PLANTILLA_FILTRADO, contexto)
    return render(request, PLANTILLA_COMPLETA, contexto)


def aviso(request, texto):
    """La ventana que informa por qué no se puede seguir y solo ofrece cerrarla."""
    return render(request, PLANTILLA_AVISO, {"aviso": texto})


def recargar():
    """
    Le pide a HTMX que recargue la pantalla de proveedores: se vuelve a armar
    con la búsqueda que tenía (está en la dirección) y muestra los mensajes.
    """
    respuesta = HttpResponse()
    respuesta["HX-Refresh"] = "true"
    return respuesta


def nombre_y_correo(proveedor):
    """El proveedor como lo nombran las confirmaciones: Distribuidora Pérez (ventas@perez.com)."""
    return f"{proveedor.nombre_proveedor} ({proveedor.correo_proveedor})"


def proveedor_a_operar(request, pk, permiso, sin_acceso):
    """
    Controla lo que comparten los pedidos de la modificación y de la baja: que
    el usuario tenga el permiso, y que el proveedor exista y esté activo.

    Devuelve el proveedor y None, o None y la ventana que informa por qué no se
    puede seguir.
    """
    if not tiene_permiso(request.user, permiso):
        return None, aviso(request, sin_acceso)
    proveedor = Proveedor.objects.filter(pk=pk).first()
    if proveedor is None:
        return None, aviso(request, "El proveedor no existe.")
    try:
        proveedor.controlar_estado()
    except ValidationError as error:
        return None, aviso(request, error.messages[0])
    return proveedor, None


# ---------------------------------------------------------------------------- catálogo


def guardar_temporal(archivo):
    """
    Guarda el archivo del catálogo en la carpeta de los temporales, con un
    nombre al azar, hasta que se acepte o se cancele la confirmación. Devuelve
    la referencia firmada que lleva la confirmación (vence a las 5 horas).
    """
    extension = os.path.splitext(archivo.name)[1].lower()
    nombre = f"{secrets.token_hex(16)}{extension}"
    carpeta = os.path.join(settings.MEDIA_ROOT, "temporales")
    os.makedirs(carpeta, exist_ok=True)
    archivo.seek(0)
    with open(os.path.join(carpeta, nombre), "wb") as temporal:
        temporal.write(archivo.read())
    return signing.dumps(
        {"temporal": nombre, "original": os.path.basename(archivo.name)}, salt=SAL_DEL_TEMPORAL
    )


def borrar_temporal(form):
    """Borra el archivo temporal de la confirmación, si lo había."""
    temporal = getattr(form, "temporal", None)
    if temporal and os.path.exists(temporal["ruta"]):
        os.remove(temporal["ruta"])


def avisar_rechazo(request, form, nombre_proveedor):
    """Si el catálogo elegido se rechazó, se lo avisa al gerente (por el sistema y por correo)."""
    if getattr(form, "catalogo_rechazado", None):
        nombre_archivo, mensajes = form.catalogo_rechazado
        avisar_rechazo_del_catalogo(nombre_proveedor, nombre_archivo, mensajes, request.user)


def resumen_del_catalogo(nombre_archivo, resumen):
    """
    El renglón de la confirmación: "Catálogo lista.xlsx: 4 productos (2 nuevos,
    1 con el precio cambiado)." o "…: no tiene cambios.".
    """
    if resumen["sin_cambios"]:
        return f"Catálogo {nombre_archivo}: no tiene cambios."
    partes = []
    if resumen["nuevos"]:
        cantidad = len(resumen["nuevos"])
        partes.append(f"{cantidad} nuevo{'s' if cantidad != 1 else ''}")
    if resumen["cambiados"]:
        partes.append(f"{len(resumen['cambiados'])} con el precio cambiado")
    total = resumen["total"]
    productos = f"{total} producto{'s' if total != 1 else ''}"
    return f"Catálogo {nombre_archivo}: {productos}" + (
        f" ({', '.join(partes)})." if partes else "."
    )


def confirmacion(request, form, proveedor, mensaje, url_aplicar, url_volver, catalogo=None):
    """
    La confirmación del alta o de la modificación: la pregunta, el resumen del
    catálogo si se eligió uno (que queda guardado como temporal), con sus
    observaciones, y los datos validados, ocultos, más la referencia al
    temporal. Si el catálogo viene de la ventana de las columnas, `catalogo`
    trae el nombre del archivo, sus productos y la referencia, con las columnas.
    """
    datos = [(campo, form.cleaned_data[campo]) for campo in form._meta.fields]
    lista = []
    if catalogo is None and form.filas_catalogo is not None:
        archivo = form.cleaned_data["archivo_excel"]
        catalogo = (os.path.basename(archivo.name), form.filas_catalogo, guardar_temporal(archivo))
    if catalogo is not None:
        nombre_archivo, filas, referencia = catalogo
        datos.append(("catalogo_temporal", referencia))
        resumen = proveedor.resumen_catalogo(filas)
        lista.append(resumen_del_catalogo(nombre_archivo, resumen))
        # Las filas que no se cargarían o quedarían sin el código del sistema,
        # en la misma lista, que se desplaza dentro de la ventana.
        if resumen["observaciones"]:
            lista.append("Observaciones:")
            lista.extend(resumen["observaciones"])
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": mensaje,
            "lista": lista,
            "url_aplicar": url_aplicar,
            "url_volver": url_volver,
            # Los datos validados viajan como campos ocultos hasta la confirmación.
            "datos": datos,
        },
    )


def limpiar_formulario(clase, form):
    """
    Cancelar de la confirmación: borra el temporal y devuelve el formulario con
    los datos que se habían cargado, validados, sin el archivo (hay que volver a
    elegirlo). Si algún dato ya no es válido, el formulario lo muestra.
    """
    form.is_valid()
    borrar_temporal(form)
    errores = [campo for campo in form.errors if campo != "catalogo_temporal"]
    if errores:
        return form
    return clase(initial={campo: form.cleaned_data[campo] for campo in form._meta.fields})


def ventana_de_columnas(request, form, referencia, muestra, url_aceptar, url_volver, columnas=None):
    """
    La ventana para elegir las columnas del catálogo: la tabla con las
    columnas del archivo, numeradas, y sus primeras filas; los desplegables,
    con las columnas reconocidas por su título ya elegidas (o lo elegido, si
    se vuelve con errores); y, ocultos, los datos validados del proveedor y la
    referencia al temporal.
    """
    titulos, filas, encontradas = muestra
    nombres = [titulo or f"Columna {numero}" for numero, titulo in enumerate(titulos, 1)]
    if columnas is not None:
        elegidas = {
            dato: columnas[f"columna_{dato}"].value() or ""
            for dato in ("codigo", "nombre", "precio")
        }
    else:
        elegidas = {dato: str(encontradas.get(dato, "")) for dato in ("codigo", "nombre", "precio")}
    desplegables = [
        {
            "nombre": f"columna_{dato}",
            "etiqueta": etiqueta,
            "elegida": elegidas[dato],
            "errores": columnas.errors.get(f"columna_{dato}", []) if columnas is not None else [],
        }
        for dato, etiqueta in (("codigo", "Código"), ("nombre", "Nombre"), ("precio", "Precio"))
    ]
    datos = [(campo, form.cleaned_data[campo]) for campo in form._meta.fields]
    datos.append(("catalogo_temporal", referencia))
    return render(
        request,
        PLANTILLA_COLUMNAS,
        {
            "columnas": [(str(numero), nombre) for numero, nombre in enumerate(nombres, 1)],
            "filas": [[celda or "—" for celda in fila] for fila in filas],
            "desplegables": desplegables,
            "errores_generales": list(columnas.non_field_errors()) if columnas is not None else [],
            "datos": datos,
            "url_aceptar": url_aceptar,
            "url_volver": url_volver,
        },
    )


def elegir_columnas(request, clase, proveedor, mostrar_formulario, pregunta, urls):
    """
    "Aceptar" de la ventana de las columnas, en el alta (sin proveedor) o en la
    modificación. Vuelve a validar los datos del proveedor, que viajaron
    ocultos, y las columnas elegidas; lee el archivo con esas columnas y, si se
    puede usar, sigue a la confirmación, con las columnas dentro de la
    referencia firmada al temporal. Si no, se rechaza como cualquier catálogo:
    el formulario con el error, sin el temporal y, en la modificación, con el
    aviso al gerente. `pregunta` arma la pregunta de la confirmación con el
    proveedor; `urls` son las de aceptar la ventana, aplicar y volver.
    """
    url_aceptar, url_aplicar, url_volver = urls
    instancia = {"instance": proveedor} if proveedor else {}
    form = clase(request.POST, **instancia)
    form.is_valid()
    columnas = ColumnasCatalogoForm(request.POST)
    columnas.is_valid()
    # Los datos del proveedor alterados, o una referencia que no sirve: el
    # formulario con sus errores. La referencia de la ventana no lleva
    # columnas, así que el formulario del proveedor no la puede leer: ese
    # error no cuenta.
    if [campo for campo in form.errors if campo != "catalogo_temporal"] or columnas.has_error(
        "catalogo_temporal"
    ):
        return mostrar_formulario(form)
    limpio = clase({campo: form.cleaned_data[campo] for campo in form._meta.fields}, **instancia)
    limpio.is_valid()
    if not columnas.is_valid():
        return ventana_de_columnas(
            request,
            limpio,
            columnas.cleaned_data["catalogo_temporal"],
            columnas.muestra,
            url_aceptar,
            url_volver,
            columnas,
        )

    archivo = columnas.temporal["archivo"]
    try:
        filas = leer_catalogo(archivo, columnas=columnas.cleaned_data["columnas"])
    except ValidationError as error:
        borrar_temporal(columnas)
        limpio.add_error("archivo_excel", error)
        if proveedor:
            avisar_rechazo_del_catalogo(
                Proveedor.objects.get(pk=proveedor.pk).nombre_proveedor,
                archivo.name,
                error.messages,
                request.user,
            )
        return mostrar_formulario(limpio)

    referencia = signing.dumps(
        dict(columnas.referencia, columnas=columnas.cleaned_data["columnas"]),
        salt=SAL_DEL_TEMPORAL,
    )
    return confirmacion(
        request,
        limpio,
        proveedor or limpio.instance,
        pregunta(proveedor or limpio.instance),
        url_aplicar,
        url_volver,
        catalogo=(archivo.name, filas, referencia),
    )


# ---------------------------------------------------------------------------- alta


def formulario_del_alta(request, form):
    return render(
        request,
        PLANTILLA_FORMULARIO,
        {
            "titulo": "Agregar proveedor",
            "url_confirmar": reverse("proveedores:confirmar_agregar_proveedor"),
            "form": form,
        },
    )


@login_required
def agregar_proveedor(request):
    """Botón "Agregar proveedor": muestra el formulario vacío del alta."""
    if not tiene_permiso(request.user, "proveedores.alta_proveedor"):
        return aviso(request, "No tiene acceso para dar de alta proveedores.")
    return formulario_del_alta(request, ProveedorAltaForm())


@login_required
@require_POST
def confirmar_agregar_proveedor(request):
    """
    Botón "Aceptar": valida los datos y, si están bien, pregunta si está seguro
    de dar de alta al proveedor. Todavía no registra nada. Si algo no es
    válido, vuelve a mostrar el formulario con cada error en su campo.
    """
    if not tiene_permiso(request.user, "proveedores.alta_proveedor"):
        return aviso(request, "No tiene acceso para dar de alta proveedores.")

    form = ProveedorAltaForm(request.POST, request.FILES)
    if not form.is_valid():
        # En el alta, un catálogo rechazado se informa solo en la ventana.
        return formulario_del_alta(request, form)

    if form.muestra_catalogo is not None:
        return ventana_de_columnas(
            request,
            form,
            guardar_temporal(form.cleaned_data["archivo_excel"]),
            form.muestra_catalogo,
            reverse("proveedores:columnas_agregar_proveedor"),
            reverse("proveedores:volver_agregar_proveedor"),
        )

    return confirmacion(
        request,
        form,
        form.instance,
        f"¿Está seguro de que quiere dar de alta al proveedor {nombre_y_correo(form.instance)}?",
        reverse("proveedores:aplicar_agregar_proveedor"),
        reverse("proveedores:volver_agregar_proveedor"),
    )


@login_required
@require_POST
def columnas_agregar_proveedor(request):
    """
    Botón "Aceptar" de la ventana de las columnas en el alta: lee el catálogo
    con las columnas elegidas y, si se puede usar, pregunta si está seguro de
    dar de alta al proveedor. Todavía no registra nada.
    """
    if not tiene_permiso(request.user, "proveedores.alta_proveedor"):
        return aviso(request, "No tiene acceso para dar de alta proveedores.")

    return elegir_columnas(
        request,
        ProveedorAltaForm,
        None,
        lambda form: formulario_del_alta(request, form),
        lambda nuevo: (
            f"¿Está seguro de que quiere dar de alta al proveedor {nombre_y_correo(nuevo)}?"
        ),
        (
            reverse("proveedores:columnas_agregar_proveedor"),
            reverse("proveedores:aplicar_agregar_proveedor"),
            reverse("proveedores:volver_agregar_proveedor"),
        ),
    )


@login_required
@require_POST
def volver_agregar_proveedor(request):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con los datos que
    el usuario había cargado. Se vuelven a validar, porque viajaron ocultos y
    pudieron cambiar: si son válidos, el formulario los muestra validados; si
    no, con el error en cada dato.
    """
    if not tiene_permiso(request.user, "proveedores.alta_proveedor"):
        return aviso(request, "No tiene acceso para dar de alta proveedores.")

    form = limpiar_formulario(ProveedorAltaForm, ProveedorAltaForm(request.POST))
    return formulario_del_alta(request, form)


@login_required
@require_POST
def aplicar_agregar_proveedor(request):
    """
    Botón "Aceptar" de la confirmación: registra al proveedor y anuncia la
    operación. Después recarga la pantalla, que muestra el mensaje arriba de
    la lista. No se le envía ningún correo al proveedor.

    Si los datos ya no son válidos (por ejemplo, otro usuario registró el mismo
    correo mientras tanto), vuelve al formulario con el error, sin recargar.
    """
    if not tiene_permiso(request.user, "proveedores.alta_proveedor"):
        return aviso(request, "No tiene acceso para dar de alta proveedores.")

    form = ProveedorAltaForm(request.POST)
    if not form.is_valid():
        return formulario_del_alta(request, form)

    datos = form.cleaned_data
    nombre = datos["nombre_proveedor"]
    try:
        ejecutar_operacion(
            request.user,
            "Alta de proveedor",
            nombre,
            Proveedor.crear,
            datos["nombre_proveedor"],
            datos["correo_proveedor"],
            datos["direccion_proveedor"],
            datos["telefono_proveedor"],
            archivo=form.temporal["archivo"] if form.temporal else None,
            responsable=request.user,
            columnas=form.temporal["columnas"] if form.temporal else None,
            despues=del_proveedor,
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return formulario_del_alta(request, form)
    except Exception:
        messages.error(request, "No se pudo registrar el proveedor.")
    else:
        messages.success(request, f'Proveedor "{nombre}" registrado con éxito.')
    finally:
        borrar_temporal(form)
    return recargar()


# ---------------------------------------------------------------------------- modificación


def formulario_de_la_modificacion(request, proveedor, form):
    return render(
        request,
        PLANTILLA_FORMULARIO,
        {
            "titulo": "Modificar proveedor",
            "url_confirmar": reverse("proveedores:confirmar_editar_proveedor", args=[proveedor.pk]),
            "form": form,
            # El catálogo actual se muestra debajo del campo (o "Sin catálogo").
            "es_modificacion": True,
            "catalogo_actual": ArchivoExcel.objects.filter(
                proveedor=proveedor, mas_reciente=True
            ).first(),
        },
    )


@login_required
def editar_proveedor(request, pk):
    """
    Botón de modificar: muestra el formulario con los datos modificables del
    proveedor (todos menos el correo), completos con su información actual.
    """
    proveedor, no_se_puede = proveedor_a_operar(
        request,
        pk,
        "proveedores.modificar_proveedor",
        "No tiene acceso para modificar proveedores.",
    )
    if no_se_puede:
        return no_se_puede
    return formulario_de_la_modificacion(
        request, proveedor, ProveedorModificacionForm(instance=proveedor)
    )


@login_required
@require_POST
def confirmar_editar_proveedor(request, pk):
    """
    Botón "Aceptar": valida los cambios y, si están bien, pregunta si está
    seguro de modificar al proveedor (con su nombre actual). Todavía no
    modifica nada.
    """
    proveedor, no_se_puede = proveedor_a_operar(
        request,
        pk,
        "proveedores.modificar_proveedor",
        "No tiene acceso para modificar proveedores.",
    )
    if no_se_puede:
        return no_se_puede

    actual = nombre_y_correo(proveedor)
    form = ProveedorModificacionForm(request.POST, request.FILES, instance=proveedor)
    if not form.is_valid():
        avisar_rechazo(request, form, Proveedor.objects.get(pk=pk).nombre_proveedor)
        return formulario_de_la_modificacion(request, proveedor, form)

    if form.muestra_catalogo is not None:
        return ventana_de_columnas(
            request,
            form,
            guardar_temporal(form.cleaned_data["archivo_excel"]),
            form.muestra_catalogo,
            reverse("proveedores:columnas_editar_proveedor", args=[pk]),
            reverse("proveedores:volver_editar_proveedor", args=[pk]),
        )

    return confirmacion(
        request,
        form,
        proveedor,
        f"¿Está seguro de que quiere modificar al proveedor {actual}?",
        reverse("proveedores:aplicar_editar_proveedor", args=[pk]),
        reverse("proveedores:volver_editar_proveedor", args=[pk]),
    )


@login_required
@require_POST
def columnas_editar_proveedor(request, pk):
    """
    Botón "Aceptar" de la ventana de las columnas en la modificación: lee el
    catálogo con las columnas elegidas y, si se puede usar, pregunta si está
    seguro de modificar al proveedor (con su nombre actual). Todavía no
    modifica nada.
    """
    proveedor, no_se_puede = proveedor_a_operar(
        request,
        pk,
        "proveedores.modificar_proveedor",
        "No tiene acceso para modificar proveedores.",
    )
    if no_se_puede:
        return no_se_puede

    # El nombre actual, antes de validar los datos nuevos.
    actual = nombre_y_correo(proveedor)
    return elegir_columnas(
        request,
        ProveedorModificacionForm,
        proveedor,
        lambda form: formulario_de_la_modificacion(request, proveedor, form),
        lambda _: f"¿Está seguro de que quiere modificar al proveedor {actual}?",
        (
            reverse("proveedores:columnas_editar_proveedor", args=[pk]),
            reverse("proveedores:aplicar_editar_proveedor", args=[pk]),
            reverse("proveedores:volver_editar_proveedor", args=[pk]),
        ),
    )


@login_required
@require_POST
def volver_editar_proveedor(request, pk):
    """
    Botón "Cancelar" de la confirmación: vuelve al formulario con los cambios.
    Se vuelven a validar, porque viajaron ocultos y pudieron cambiar.
    """
    proveedor, no_se_puede = proveedor_a_operar(
        request,
        pk,
        "proveedores.modificar_proveedor",
        "No tiene acceso para modificar proveedores.",
    )
    if no_se_puede:
        return no_se_puede

    form = limpiar_formulario(
        ProveedorModificacionForm, ProveedorModificacionForm(request.POST, instance=proveedor)
    )
    return formulario_de_la_modificacion(request, proveedor, form)


@login_required
@require_POST
def aplicar_editar_proveedor(request, pk):
    """
    Botón "Aceptar" de la confirmación: guarda los cambios y anuncia la
    operación, con el nombre nuevo. Después recarga la pantalla, que muestra el
    mensaje arriba de la lista. No se le envía ningún correo al proveedor.

    Si los datos ya no son válidos, vuelve al formulario con el error; si el
    proveedor se dio de baja mientras tanto, lo informa.
    """
    proveedor, no_se_puede = proveedor_a_operar(
        request,
        pk,
        "proveedores.modificar_proveedor",
        "No tiene acceso para modificar proveedores.",
    )
    if no_se_puede:
        return no_se_puede

    form = ProveedorModificacionForm(request.POST, instance=Proveedor.objects.get(pk=pk))
    if not form.is_valid():
        return formulario_de_la_modificacion(request, proveedor, form)

    datos = form.cleaned_data
    nombre = datos["nombre_proveedor"]
    sin_cambios = (
        bool(form.temporal) and proveedor.resumen_catalogo(form.temporal["filas"])["sin_cambios"]
    )
    try:
        ejecutar_operacion(
            request.user,
            "Modificación de proveedor",
            nombre,
            proveedor.modificar,
            datos["nombre_proveedor"],
            datos["direccion_proveedor"],
            datos["telefono_proveedor"],
            archivo=form.temporal["archivo"] if form.temporal else None,
            responsable=request.user,
            columnas=form.temporal["columnas"] if form.temporal else None,
            antes=lambda: del_proveedor(proveedor),
            despues=lambda _: del_proveedor(proveedor),
        )
    except ValidationError as error:
        form.agregar_errores(error)
        return formulario_de_la_modificacion(request, proveedor, form)
    except Exception:
        messages.error(request, "No se pudo modificar el proveedor.")
    else:
        aviso_del_catalogo = " El catálogo no tiene cambios." if sin_cambios else ""
        messages.success(request, f'Proveedor "{nombre}" modificado con éxito.{aviso_del_catalogo}')
    finally:
        borrar_temporal(form)
    return recargar()


# ---------------------------------------------------------------------------- baja


def confirmacion_de_la_baja(request, proveedor, form=None):
    """La confirmación de la baja, con el aviso y el campo de la contraseña."""
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                "¿Está seguro de que quiere dar de baja al proveedor "
                f"{nombre_y_correo(proveedor)}?"
            ),
            "detalle": (
                "El proveedor dejará de estar disponible para consultas de disponibilidad y "
                "pedidos, y sus catálogos dejarán de procesarse."
            ),
            "url_aplicar": reverse("proveedores:aplicar_baja_proveedor", args=[proveedor.pk]),
            "pedir_password": True,
            "form": form,
            "datos": [],
        },
    )


@login_required
def baja_proveedor(request, pk):
    """
    Botón de dar de baja: si el proveedor tiene pedidos o consultas de
    disponibilidad pendientes, los informa; si no, pregunta si está seguro de
    darlo de baja y pide la contraseña. Todavía no da de baja nada.
    """
    proveedor, no_se_puede = proveedor_a_operar(
        request, pk, "proveedores.baja_proveedor", "No tiene acceso para dar de baja proveedores."
    )
    if no_se_puede:
        return no_se_puede

    try:
        proveedor.controlar_estado(para_la_baja=True)
    except ValidationError as error:
        return aviso(request, error.messages[0])

    return confirmacion_de_la_baja(request, proveedor)


@login_required
@require_POST
def aplicar_baja_proveedor(request, pk):
    """
    Botón "Aceptar" de la confirmación: con la contraseña correcta del usuario,
    da de baja al proveedor (conservando sus datos y su historial) y anuncia la
    operación. Después recarga la pantalla, que muestra el mensaje. No se le
    envía ningún correo al proveedor.

    Con la contraseña incorrecta o vacía, vuelve la confirmación con el error.
    Si mientras tanto el proveedor pasó a tener pendientes, el modelo lo
    rechaza y la ventana de aviso lo informa, sin dar de baja.
    """
    proveedor, no_se_puede = proveedor_a_operar(
        request, pk, "proveedores.baja_proveedor", "No tiene acceso para dar de baja proveedores."
    )
    if no_se_puede:
        return no_se_puede

    form = ConfirmacionContrasenaForm(request.POST, usuario=request.user)
    if not form.is_valid():
        return confirmacion_de_la_baja(request, proveedor, form)

    nombre = proveedor.nombre_proveedor
    try:
        ejecutar_operacion(
            request.user,
            "Baja de proveedor",
            nombre,
            proveedor.dar_baja,
            antes=lambda: del_proveedor(proveedor),
            despues=lambda _: del_proveedor(proveedor),
        )
    except ValidationError as error:
        return aviso(request, error.messages[0])
    except Exception:
        messages.error(request, "No se pudo dar de baja el proveedor.")
    else:
        messages.success(request, f'Proveedor "{nombre}" dado de baja con éxito.')
    return recargar()


# ---------------------------------------------------------------------------- ver el catálogo


@login_required
def ver_catalogo(request, pk):
    """
    Botón "Ver catálogo": la ventana con el catálogo de precios del proveedor
    (el archivo más reciente, con su fecha, y todos sus productos, por nombre),
    o el aviso de que todavía no tiene uno. Se puede ver también el de un
    proveedor dado de baja. Es una consulta: no se anuncia.
    """
    if not tiene_permiso(request.user, "proveedores.ver_proveedores"):
        return aviso(request, "No tiene acceso a los proveedores.")
    proveedor = Proveedor.objects.filter(pk=pk).first()
    if proveedor is None:
        return aviso(request, "El proveedor no existe.")

    archivo = ArchivoExcel.objects.filter(proveedor=proveedor, mas_reciente=True).first()
    catalogo = CatalogoPrecios.objects.filter(proveedor=proveedor).first()
    items = (
        list(catalogo.items.order_by(Lower("nombre_producto"), "pk"))
        if catalogo and archivo
        else []
    )
    return render(
        request,
        PLANTILLA_CATALOGO,
        {
            "proveedor": proveedor,
            "archivo": archivo,
            "items": items,
            # El botón de la edición manual: con el permiso de modificar
            # proveedores, un proveedor activo y un catálogo.
            "puede_modificar": bool(items)
            and not proveedor.baja
            and tiene_permiso(request.user, "proveedores.modificar_proveedor"),
        },
    )


@login_required
def descargar_catalogo(request, pk):
    """
    Botón "Descargar" de la ventana del catálogo: entrega el archivo más
    reciente del proveedor, con su nombre original. Los archivos no son
    públicos: se controla el permiso antes de entregarlo. Sin catálogo, o si
    el archivo ya no está en el disco, no existe.
    """
    if not tiene_permiso(request.user, "proveedores.ver_proveedores"):
        return render(request, PLANTILLA_SIN_ACCESO, {"pantalla": "los proveedores"})
    archivo = ArchivoExcel.objects.filter(proveedor_id=pk, mas_reciente=True).first()
    if archivo is None or not archivo.archivo.storage.exists(archivo.archivo.name):
        raise Http404("El catálogo no existe.")
    return FileResponse(
        archivo.archivo.open("rb"), as_attachment=True, filename=archivo.nombre_archivo
    )


# ---------------------------------------------------------------------------- catálogos por correo


@login_required
@require_POST
def procesar_correos(request):
    """
    Botón "Procesar correos": revisa en el momento la casilla de los catálogos,
    como el comando revisar_catalogos, sin esperar a la revisión programada.
    Procesa los catálogos que mandaron los proveedores (se anuncian y se avisan
    como siempre) y recarga la pantalla con cuántos correos se revisaron, o
    con por qué no se pudo revisar la casilla.
    """
    if not tiene_permiso(request.user, "proveedores.modificar_proveedor"):
        return aviso(request, "No tiene acceso para modificar proveedores.")

    revisados = revisar_catalogos()
    if revisados is None:
        messages.error(
            request,
            "No se revisó la casilla: no está configurada, hay otra revisión en curso o no se "
            "pudo conectar.",
        )
    elif revisados == 1:
        messages.success(request, "Se revisó 1 correo.")
    else:
        messages.success(request, f"Se revisaron {revisados} correos.")
    return recargar()


# ------------------------------------------------------------- edición manual del catálogo
#
# El gerente modifica a mano el código del sistema, el nombre y el precio de
# las filas del catálogo: el modo edición, la confirmación, volver y aplicar.


def catalogo_a_modificar(request, pk):
    """
    Lo que comparten los pedidos de la edición manual: el permiso de modificar
    proveedores, el proveedor activo y su catálogo. Devuelve el proveedor, el
    catálogo y None, o None, None y la ventana que informa por qué no se puede.
    """
    proveedor, no_se_puede = proveedor_a_operar(
        request,
        pk,
        "proveedores.modificar_proveedor",
        "No tiene acceso para modificar proveedores.",
    )
    if no_se_puede:
        return None, None, no_se_puede
    catalogo = CatalogoPrecios.objects.filter(proveedor=proveedor).first()
    if catalogo is None:
        return None, None, aviso(request, "El proveedor todavía no tiene un catálogo.")
    return proveedor, catalogo, None


def importe(valor):
    """Un importe como en la confirmación: 8.200,00."""
    return pesos(valor)[2:]


def ventana_de_edicion(request, proveedor, catalogo, enviados=None, errores=None, generales=()):
    """
    El modo edición: la tabla del catálogo, por nombre, con el código del
    proveedor fijo y los campos del código del sistema, el nombre y el precio.
    Cada fila lleva lo que muestra la base (para que el script envíe solo las
    cambiadas y el servidor sepa si el catálogo cambió); las enviadas, lo que
    se había escrito, con sus errores.
    """
    enviados = enviados or {}
    errores = errores or {}
    filas = []
    for item in catalogo.items.order_by(Lower("nombre_producto"), "pk"):
        cod, nombre, precio = enviados.get(
            item.cod_prod_prov, (item.cod_producto, item.nombre_producto, item.precio_compra)
        )
        filas.append(
            {
                "cod_prod_prov": item.cod_prod_prov,
                "cod_producto": cod,
                "nombre": nombre,
                "precio": f"{precio:.2f}" if precio is not None else "",
                "antes_cod_producto": item.cod_producto,
                "antes_nombre": item.nombre_producto,
                "antes_precio": f"{item.precio_compra:.2f}",
                "errores": errores.get(item.cod_prod_prov, []),
            }
        )
    return render(
        request,
        PLANTILLA_EDITAR_CATALOGO,
        {"proveedor": proveedor, "filas": filas, "generales": list(generales)},
    )


def edicion_con_el_error(request, proveedor, catalogo, enviados, error):
    """
    El modo edición después de un error de los cambios: si el catálogo cambió
    (o lo enviado está alterado), con los datos actuales y el aviso; si no,
    con lo escrito y cada error en su fila (los generales, arriba).
    """
    if hasattr(error, "error_dict"):
        return ventana_de_edicion(request, proveedor, catalogo, enviados, error.message_dict)
    if any(e.code == "cambio" for e in error.error_list):
        return ventana_de_edicion(request, proveedor, catalogo, generales=error.messages)
    return ventana_de_edicion(request, proveedor, catalogo, enviados, generales=error.messages)


def lineas_de_la_edicion(catalogo, nuevos):
    """
    Una línea por fila cambiada, para la confirmación: "LT-01: precio 950,00 →
    990,00"; varios cambios de una fila, separados por "; ".
    """
    actuales = {
        item.cod_prod_prov: item for item in catalogo.items.filter(cod_prod_prov__in=nuevos)
    }
    lineas = []
    for codigo in sorted(nuevos):
        cod, nombre, precio = nuevos[codigo]
        item = actuales[codigo]
        partes = []
        if cod != item.cod_producto:
            partes.append(f"código del sistema {item.cod_producto or '—'} → {cod or '—'}")
        if nombre != item.nombre_producto:
            partes.append(f'nombre "{item.nombre_producto}" → "{nombre}"')
        if precio != item.precio_compra:
            partes.append(f"precio {importe(item.precio_compra)} → {importe(precio)}")
        lineas.append(f"{codigo}: {'; '.join(partes)}")
    return lineas


def datos_de_la_edicion(cambios, mostrados):
    """Los cambios y lo mostrado, como campos ocultos en listas, hasta "Aceptar"."""
    datos = []
    for fila, (cod, nombre, precio) in cambios.items():
        antes_cod, antes_nombre, antes_precio = mostrados[fila]
        datos += [
            ("fila", fila),
            ("cod_producto", cod),
            ("nombre", nombre),
            ("precio", f"{precio:.2f}" if precio is not None else ""),
            ("antes_cod_producto", antes_cod),
            ("antes_nombre", antes_nombre),
            ("antes_precio", f"{antes_precio:.2f}"),
        ]
    return datos


@login_required
def editar_catalogo(request, pk):
    """Botón "Modificar catálogo manualmente": el modo edición, con los datos actuales."""
    proveedor, catalogo, no_se_puede = catalogo_a_modificar(request, pk)
    if no_se_puede:
        return no_se_puede
    return ventana_de_edicion(request, proveedor, catalogo)


@login_required
@require_POST
def confirmar_catalogo(request, pk):
    """
    Botón "Aceptar" del modo edición: controla las filas cambiadas y, si están
    bien, pregunta si está seguro, con una línea por fila. Todavía no guarda
    nada. Si algo no está bien, vuelve al modo edición con los errores.
    """
    proveedor, catalogo, no_se_puede = catalogo_a_modificar(request, pk)
    if no_se_puede:
        return no_se_puede

    form = EdicionCatalogoForm(request.POST)
    if not form.is_valid():
        return edicion_con_el_error(
            request, proveedor, catalogo, {}, ValidationError(form.non_field_errors().as_data())
        )
    cambios, mostrados = form.cleaned_data["cambios"], form.cleaned_data["mostrados"]
    try:
        nuevos = catalogo.revisar_cambios(cambios, mostrados)
    except ValidationError as error:
        return edicion_con_el_error(request, proveedor, catalogo, cambios, error)

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                "¿Está seguro de que quiere modificar el catálogo de "
                f"{proveedor.nombre_proveedor}?"
            ),
            "lista": lineas_de_la_edicion(catalogo, nuevos),
            "url_aplicar": reverse("proveedores:aplicar_catalogo", args=[pk]),
            "url_volver": reverse("proveedores:volver_catalogo", args=[pk]),
            # Los datos validados viajan como campos ocultos hasta "Aceptar".
            "datos": datos_de_la_edicion(cambios, mostrados),
        },
    )


@login_required
@require_POST
def volver_catalogo(request, pk):
    """Botón "Cancelar" de la confirmación: vuelve al modo edición con lo escrito."""
    proveedor, catalogo, no_se_puede = catalogo_a_modificar(request, pk)
    if no_se_puede:
        return no_se_puede

    form = EdicionCatalogoForm(request.POST)
    if not form.is_valid():
        return edicion_con_el_error(
            request, proveedor, catalogo, {}, ValidationError(form.non_field_errors().as_data())
        )
    return ventana_de_edicion(request, proveedor, catalogo, form.cleaned_data["cambios"])


@login_required
@require_POST
def aplicar_catalogo(request, pk):
    """
    Botón "Aceptar" de la confirmación: guarda los cambios y los anuncia, y
    recarga la pantalla con el mensaje. Si algo ya no está bien (por ejemplo,
    el catálogo cambió mientras tanto), vuelve al modo edición con el error;
    una falla inesperada no guarda nada y se informa y se anuncia.
    """
    proveedor, catalogo, no_se_puede = catalogo_a_modificar(request, pk)
    if no_se_puede:
        return no_se_puede

    form = EdicionCatalogoForm(request.POST)
    if not form.is_valid():
        return edicion_con_el_error(
            request, proveedor, catalogo, {}, ValidationError(form.non_field_errors().as_data())
        )
    cambios, mostrados = form.cleaned_data["cambios"], form.cleaned_data["mostrados"]
    try:
        catalogo.modificar_filas(cambios, mostrados, responsable=request.user)
    except ValidationError as error:
        return edicion_con_el_error(request, proveedor, catalogo, cambios, error)
    except Exception as falla:
        registro.exception("No se pudo modificar el catálogo a mano.")
        operacion_realizada.send_robust(
            sender=None,
            usuario=request.user,
            operacion="Modificación manual de catálogo",
            detalle=detalle_de_la_edicion(proveedor.nombre_proveedor, cambios),
            exito=False,
            error=str(falla),
        )
        messages.error(request, "No se pudo modificar el catálogo.")
    else:
        messages.success(
            request, f'Catálogo de "{proveedor.nombre_proveedor}" modificado con éxito.'
        )
    return recargar()


# ---------------------------------------------------------------------------- los pendientes


@login_required
def pendientes_proveedor(request, pk):
    """
    Botón "Ver pendientes": la ventana con las consultas de disponibilidad
    pendientes del proveedor (las pendientes y las respondidas, con lo que
    respondió en cada una) y sus pedidos pendientes. Se puede ver también la
    de un proveedor dado de baja. Antes cierra las vencidas, para no mostrar
    una vencida como pendiente. Es una consulta: no se anuncia.
    """
    if not tiene_permiso(request.user, "proveedores.ver_proveedores"):
        return aviso(request, "No tiene acceso a los proveedores.")
    Consulta.cerrar_vencidas()
    proveedor = Proveedor.objects.filter(pk=pk).first()
    if proveedor is None:
        return aviso(request, "El proveedor no existe.")

    consultas = list(proveedor.consultas_pendientes())
    # La respuesta del proveedor en cada consulta: si respondió, si falta o si
    # no le llegó el correo.
    respuestas = {
        respuesta.consulta_id: respuesta
        for respuesta in RespuestaProveedor.objects.filter(
            proveedor=proveedor, consulta__in=consultas
        )
    }
    return render(
        request,
        PLANTILLA_PENDIENTES,
        {
            "proveedor": proveedor,
            "filas": [(consulta, respuestas[consulta.pk]) for consulta in consultas],
            "pedidos": pedidos_pendientes_del_proveedor(proveedor),
        },
    )
