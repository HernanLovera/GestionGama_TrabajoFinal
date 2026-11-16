import os
import secrets
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.comun.operaciones import ejecutar_operacion
from apps.usuarios.servicios import tiene_permiso

from ..buzon import revisar_catalogos
from ..forms import (
    SAL_DEL_TEMPORAL,
    ConfirmacionContrasenaForm,
    FiltroProveedoresForm,
    ProveedorAltaForm,
    ProveedorModificacionForm,
)
from ..models import ArchivoExcel, CatalogoPrecios, Proveedor
from ..tasks import avisar_rechazo_del_catalogo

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
    1 con el precio cambiado, 1 que ya no está)." o "…: no tiene cambios.".
    """
    if resumen["sin_cambios"]:
        return f"Catálogo {nombre_archivo}: no tiene cambios."
    partes = []
    if resumen["nuevos"]:
        cantidad = len(resumen["nuevos"])
        partes.append(f"{cantidad} nuevo{'s' if cantidad != 1 else ''}")
    if resumen["cambiados"]:
        partes.append(f"{len(resumen['cambiados'])} con el precio cambiado")
    if resumen["quitados"]:
        cantidad = len(resumen["quitados"])
        partes.append(f"{cantidad} {'que ya no está' if cantidad == 1 else 'que ya no están'}")
    total = resumen["total"]
    productos = f"{total} producto{'s' if total != 1 else ''}"
    return f"Catálogo {nombre_archivo}: {productos}" + (
        f" ({', '.join(partes)})." if partes else "."
    )


def confirmacion(request, form, proveedor, mensaje, url_aplicar, url_volver):
    """
    La confirmación del alta o de la modificación: la pregunta, el resumen del
    catálogo si se eligió uno (que queda guardado como temporal) y los datos
    validados, ocultos, más la referencia al temporal.
    """
    datos = [(campo, form.cleaned_data[campo]) for campo in form._meta.fields]
    lista = []
    if form.filas_catalogo is not None:
        archivo = form.cleaned_data["archivo_excel"]
        datos.append(("catalogo_temporal", guardar_temporal(archivo)))
        nombre_archivo = os.path.basename(archivo.name)
        lista.append(
            resumen_del_catalogo(nombre_archivo, proveedor.resumen_catalogo(form.filas_catalogo))
        )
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
        ejecutar_operacion(request.user, "Baja de proveedor", nombre, proveedor.dar_baja)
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
    (el archivo más reciente, con su fecha, y todos sus productos, por código),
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
    items = list(catalogo.items.order_by("cod_producto")) if catalogo and archivo else []
    return render(
        request,
        PLANTILLA_CATALOGO,
        {"proveedor": proveedor, "archivo": archivo, "items": items},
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
