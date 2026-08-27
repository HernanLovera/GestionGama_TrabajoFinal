import json  # noqa
from datetime import date, datetime
from decimal import Decimal  # noqa

from django.contrib import messages  # noqa
from django.contrib.auth.decorators import login_required  # noqa
from django.core.paginator import Paginator
from django.http import Http404, HttpResponse  # noqa
from django.shortcuts import get_object_or_404, render  # noqa
from django.urls import reverse  # noqa
from django.views.decorators.http import require_POST  # noqa

from .forms import (  # noqa
    DescuentoExpiracionEditarForm,
    DescuentoExpiracionForm,
    DescuentoNormalEditarForm,
    DescuentoNormalForm,
    DescuentoPlazoEditarForm,
    DescuentoPlazoForm,
    LotesForm,
    buscar_productos,
    buscar_productos_expirables,
    resolver_producto,
)
from .models import DescuentoExpiracion, DescuentoNormal, DescuentoPlazo

# Cantidad de descuentos por página. Se pagina en lugar de traer todo de una vez
# porque el RNF-09 exige tiempos de respuesta por debajo de 5 segundos.
DESCUENTOS_POR_PAGINA = 15

PLANTILLA_COMPLETA = "descuentos/descuentos.html"
PLANTILLA_ALTA = "descuentos/partials/_modal_agregar_descuento.html"
PLANTILLA_CONFIRMAR = "descuentos/partials/_modal_confirmar_descuento.html"
PLANTILLA_RESULTADOS = "descuentos/partials/_resultados_productos.html"
PLANTILLA_EDITAR = "descuentos/partials/_modal_editar_descuento.html"
PLANTILLA_CONFIRMAR_ACCION = "descuentos/partials/_modal_confirmar_accion.html"
PLANTILLA_PRODUCTOS_PLAZO = "descuentos/partials/_modal_productos_plazo.html"
PLANTILLA_ALTA_PLAZO = "descuentos/partials/_modal_agregar_plazo.html"
PLANTILLA_SUGERENCIAS = "descuentos/partials/_sugerencias_productos.html"
PLANTILLA_EDITAR_PLAZO = "descuentos/partials/_modal_editar_plazo.html"
PLANTILLA_ALTA_EXPIRACION = "descuentos/partials/_modal_agregar_expiracion.html"
PLANTILLA_SUGERENCIAS_EXP = "descuentos/partials/_sugerencias_expirables.html"
PLANTILLA_EDITAR_EXPIRACION = "descuentos/partials/_modal_editar_expiracion.html"
PLANTILLA_LOTES = "descuentos/partials/_modal_lotes.html"

# Cada pestaña resuelve su fragmento de tabla. Centralizarlo en un diccionario
# evita repetir el mismo if en la vista.
PESTANAS = {
    "normal": "descuentos/partials/_tabla_normal.html",
    "plazo": "descuentos/partials/_tabla_plazo.html",
    "expiracion": "descuentos/partials/_tabla_expiracion.html",
}

# Los descuentos normales son el tipo más simple y el más habitual, así que la
# pantalla abre en ellos.
PESTANA_POR_DEFECTO = "normal"


def esta_vigente(desde, hasta, hoy=None):
    """
    Indica si la fecha de hoy cae dentro del rango de un plazo.

    Los plazos se definen con día y mes, sin año, porque se repiten todas las
    temporadas: fijar el año obligaría a recrear cada descuento estacional cada
    año.

    Eso hace que la comparación no pueda ser una simple resta de fechas. Se
    comparan tuplas (mes, día), que ordenan igual que el calendario.

    HAY DOS CASOS

    El habitual es un rango que empieza y termina dentro del mismo año, como
    junio a agosto: hoy debe estar entre ambos extremos.

    El otro cruza el fin de año, como diciembre a febrero. Ahí la condición se
    invierte: hoy está dentro si es posterior al inicio O anterior al fin. Sin
    contemplarlo, un descuento de temporada de verano nunca figuraría como
    vigente.

    Args:
        desde: fecha de inicio del plazo; solo se usan su día y su mes.
        hasta: fecha de fin del plazo; ídem.
        hoy:   fecha contra la cual comparar. Se puede pasar para probar la
               función sin depender del día en que se ejecute.

    Returns:
        bool: True si el plazo está transcurriendo.
    """
    if hoy is None:
        hoy = date.today()

    inicio = (desde.month, desde.day)
    fin = (hasta.month, hasta.day)
    actual = (hoy.month, hoy.day)

    if inicio <= fin:
        return inicio <= actual <= fin

    # El rango cruza el fin de año: diciembre a febrero, por ejemplo.
    return actual >= inicio or actual <= fin


# ----------------------------------------------------------------------------
# DATOS DE EJEMPLO
# ----------------------------------------------------------------------------
# El precio rebajado se guarda ya calculado porque estos datos son de ejemplo.
# Al implementar el modelo será una propiedad derivada del producto y el
# porcentaje: almacenarlo permitiría que quedara desfasado si el precio del
# producto cambiara.


def _leer(item, campo):
    """
    Lee un campo de un descuento, sea instancia del modelo o diccionario.

    Convive con las dos formas porque los descuentos normales ya salen de la
    base, mientras que los de plazo y expiración siguen siendo datos de ejemplo
    hasta que se implementen sus modelos.

    Cuando existan los tres modelos, esta función desaparece y los filtros
    pasan a ser un .filter() sobre el queryset.
    """
    if isinstance(item, dict):
        return item.get(campo)
    return getattr(item, campo, None)


def _aplicar_filtros(descuentos, filtros):
    """
    Aplica los filtros al listado de descuentos.

    Trabaja sobre una lista de Python y no sobre un queryset porque debe
    atender a la vez a los descuentos reales y a los de ejemplo. Al implementar
    los tres modelos, cada bloque pasará a ser un .filter() con la misma lógica
    expresada de otra forma.
    """
    resultado = list(descuentos)

    if filtros["estado"] == "activos":
        resultado = [d for d in resultado if _leer(d, "activo")]
    elif filtros["estado"] == "inactivos":
        resultado = [d for d in resultado if not _leer(d, "activo")]

    if filtros["q"]:
        termino = filtros["q"].lower()
        resultado = [d for d in resultado if termino in (_leer(d, "nombre") or "").lower()]

    return resultado


def _querystring_sin_pagina(request):
    """
    Devuelve los parámetros GET actuales sin el número de página.

    Se usa para construir los enlaces de paginación conservando los filtros y la
    pestaña activa, sin que queden dos parámetros "page" en la misma URL.
    """
    parametros = request.GET.copy()
    parametros.pop("page", None)
    return parametros.urlencode()


@login_required
def descuentos(request):
    """
    Pantalla de descuentos (RF-08, RF-09).

    Atiende las dos pestañas con la misma vista: el parámetro "pestana" decide
    qué conjunto de datos y qué fragmento de tabla se usan.

    Resolverlo en una sola vista y no en dos evita duplicar la lógica de
    filtrado y paginación, que es idéntica para ambos tipos.

    Filtros soportados:
        estado  - todos / activos / inactivos
        q       - nombre del descuento

    Igual que en inventario y ventas, una carga normal devuelve la pantalla
    completa y una petición de HTMX devuelve solo el fragmento de la tabla.
    """
    pestana = request.GET.get("pestana", PESTANA_POR_DEFECTO)

    # Una pestaña desconocida cae en la de por defecto en lugar de dar error: el
    # parámetro viene de la URL y puede escribirse a mano.
    if pestana not in PESTANAS:
        pestana = PESTANA_POR_DEFECTO

    filtros = {
        "estado": request.GET.get("estado", "todos"),
        "q": request.GET.get("q", "").strip(),
    }

    if pestana == "expiracion":
        DescuentoExpiracion.limpiar_vencidos_de_todos()

    # Cada pestaña trabaja sobre su propio conjunto. Un diccionario en lugar de
    # una cadena de if mantiene la correspondencia visible de un vistazo y
    # evita que agregar un cuarto tipo obligue a rastrear condicionales.
    ORIGENES = {
        "normal": list(
            DescuentoNormal.objects.select_related("producto_empaquetado", "producto_fraccionado")
        ),
        "plazo": list(
            DescuentoPlazo.objects.prefetch_related(
                "productos_empaquetados", "productos_fraccionados"
            )
        ),
        "expiracion": list(
            DescuentoExpiracion.objects.select_related(
                "producto_empaquetado", "producto_fraccionado"
            ).prefetch_related("lotes")
        ),
    }
    origen = ORIGENES[pestana]
    lista = _aplicar_filtros(origen, filtros)

    total_resultados = len(lista)

    paginador = Paginator(lista, DESCUENTOS_POR_PAGINA)
    pagina = paginador.get_page(request.GET.get("page"))

    # El rango de páginas se calcula acá y no en el template porque los
    # templates de Django no permiten llamar métodos con argumentos.
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    contexto = {
        "descuentos": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        "filtros": filtros,
        "pestana": pestana,
        "plantilla_tabla": PESTANAS[pestana],
        "querystring": _querystring_sin_pagina(request),
    }

    # Al filtrar o paginar se devuelve solo la tabla. Al cambiar de pestaña se
    # devuelve la pantalla entera, porque también cambian los filtros visibles y
    # el encabezado de la tabla.
    if request.htmx and request.headers.get("HX-Target") == "tabla-descuentos":
        return render(request, PESTANAS[pestana], contexto)

    return render(request, PLANTILLA_COMPLETA, contexto)


def _redirigir_al_listado(pestana="normal"):
    """
    Cierra el modal y recarga el listado en la pestaña indicada.

    HX-Redirect le indica a HTMX que haga una navegación completa en lugar de
    insertar la respuesta como fragmento. Se prefiere a intercambiar solo la
    tabla porque tras un alta también cambia el contador de descuentos.
    """
    destino = f"{reverse('descuentos:descuentos')}?pestana={pestana}"

    respuesta = HttpResponse(status=204)
    respuesta["HX-Redirect"] = destino
    return respuesta


def _producto_seleccionado(identificador):
    """
    Recupera los datos del producto elegido, para mostrarlo en el formulario.

    Devuelve None si el identificador está vacío o no resuelve a nada: el
    formulario simplemente no muestra ninguna selección.
    """
    if not identificador:
        return None

    try:
        empaquetado, fraccionado = resolver_producto(identificador)
    except ValueError:
        return None

    producto = empaquetado or fraccionado

    if producto is None:
        return None

    return {
        "identificador": identificador,
        "nombre": producto.nombre,
        "codigo": producto.codigo,
        "precio_venta": producto.precio_venta,
        "stock": int(producto.cantidad_stock),
    }


def _contexto_alta(form):
    """
    Contexto del modal de alta.

    Se factoriza porque los tres pasos del flujo pueden devolver este mismo
    formulario: el primero para mostrarlo, y los otros dos si la validación
    falla.
    """
    # El producto elegido se resuelve desde el valor del campo, no desde
    # cleaned_data: cuando el formulario trae errores, cleaned_data puede no
    # incluirlo, y la selección igual debe seguir visible.
    identificador = form.data.get("producto", "") if form.is_bound else ""

    return {
        "form": form,
        "seleccionado": _producto_seleccionado(identificador),
    }


@login_required
def agregar_descuento(request):
    """Muestra el formulario de alta vacío (paso 1)."""
    return render(request, PLANTILLA_ALTA, _contexto_alta(DescuentoNormalForm()))


@login_required
def buscar_producto_descuento(request):
    """
    Busca productos para el selector del formulario.

    Devuelve las coincidencias como fragmento HTML, que HTMX inserta debajo del
    campo de búsqueda a medida que el usuario escribe.
    """
    termino = request.GET.get("busqueda", "").strip()

    return render(
        request,
        PLANTILLA_RESULTADOS,
        {"productos": buscar_productos(termino), "termino": termino},
    )


@login_required
@require_POST
def confirmar_descuento(request):
    """
    Valida los datos y pide confirmación (paso 2).

    Si la validación falla se vuelve a mostrar el formulario con los errores,
    conservando tanto los campos como el producto ya seleccionado.
    """
    form = DescuentoNormalForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA, _contexto_alta(form))

    # Se reenvían los datos tal como llegaron: los objetos de Python que
    # produce cleaned_data no sobrevivirían al viaje por campos ocultos.
    datos = {campo: request.POST.get(campo, "") for campo in form.fields}

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "datos": datos.items(),
            "descuento": form.instance,
            "seleccionado": _producto_seleccionado(datos["producto"]),
            "url_aplicar": reverse("descuentos:aplicar_descuento"),
            "url_volver": reverse("descuentos:volver_descuento"),
        },
    )


@login_required
@require_POST
def volver_descuento(request):
    """
    Regresa al formulario conservando lo que el usuario había cargado.

    Es lo que hace el botón Cancelar de la confirmación. Volver al listado
    obligaría a buscar el producto de nuevo por corregir un porcentaje mal
    tipeado.
    """
    return render(request, PLANTILLA_ALTA, _contexto_alta(DescuentoNormalForm(request.POST)))


@login_required
@require_POST
def aplicar_descuento(request):
    """
    Da de alta el descuento (paso 3).

    Se revalidan los datos: llegan como campos ocultos del paso anterior, y
    nada impide que alguien los altere antes de enviarlos. Esa revalidación
    detecta además si otro usuario creó un descuento sobre el mismo producto
    mientras tanto.
    """
    form = DescuentoNormalForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA, _contexto_alta(form))

    descuento = form.save()

    messages.success(
        request,
        f"Se creó el descuento {descuento.nombre} sobre {descuento.producto.nombre}.",
    )
    return _redirigir_al_listado()


def _volver_al_listado(request):
    """
    Cierra el modal y recarga el listado conservando los filtros aplicados.

    Se redirige a la URL desde la que vino el usuario y no a la pantalla
    limpia: si estaba filtrando por descuentos activos y desactiva uno, la fila
    debe desaparecer del listado, y eso solo ocurre si el filtro sigue puesto.

    HTTP_REFERER puede faltar, así que se cae al listado sin filtros como
    último recurso.
    """
    destino = request.META.get("HTTP_REFERER") or reverse("descuentos:descuentos")

    respuesta = HttpResponse(status=204)
    respuesta["HX-Redirect"] = destino
    return respuesta


def _obtener_descuento(pk):
    """Recupera un descuento normal por su clave primaria."""
    return get_object_or_404(
        DescuentoNormal.objects.select_related("producto_empaquetado", "producto_fraccionado"),
        pk=pk,
    )


# ##############################################################################
# EDICIÓN (RF-07)
#
# Mismo patrón de tres pasos que el resto del sistema: formulario,
# confirmación y aplicación.
# ##############################################################################


@login_required
def editar_descuento(request, pk):
    """Muestra el formulario de edición con los valores actuales (paso 1)."""
    descuento = _obtener_descuento(pk)

    return render(
        request,
        PLANTILLA_EDITAR,
        {
            "descuento": descuento,
            "form": DescuentoNormalEditarForm(instance=descuento),
        },
    )


@login_required
@require_POST
def confirmar_editar_descuento(request, pk):
    """
    Valida los datos y pide confirmación (paso 2).

    El mensaje incluye el precio que va a quedar: es lo que permite advertir un
    porcentaje mal tipeado antes de que el descuento entre en vigencia, y no
    después de la primera venta.
    """
    descuento = _obtener_descuento(pk)
    form = DescuentoNormalEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR,
            {"descuento": descuento, "form": form},
        )

    # form.instance ya tiene los valores nuevos aplicados en memoria, así que
    # sus propiedades de precio reflejan el resultado del cambio sin necesidad
    # de guardarlo.
    nuevo_precio = form.instance.precio_rebajado

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea modificar este descuento?",
            "detalle": (
                f"{descuento.producto.nombre} pasará a costar "
                f"$ {nuevo_precio} con un {form.cleaned_data['porcentaje']}% "
                f"de descuento."
            ),
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_editar_descuento", args=[pk]),
            "url_volver": reverse("descuentos:volver_editar_descuento", args=[pk]),
        },
    )


@login_required
@require_POST
def volver_editar_descuento(request, pk):
    """
    Regresa al formulario conservando lo que el usuario había cargado.

    Es lo que hace el botón Cancelar de la confirmación.
    """
    descuento = _obtener_descuento(pk)

    return render(
        request,
        PLANTILLA_EDITAR,
        {
            "descuento": descuento,
            "form": DescuentoNormalEditarForm(request.POST, instance=descuento),
        },
    )


@login_required
@require_POST
def aplicar_editar_descuento(request, pk):
    """
    Guarda los cambios del descuento (paso 3).

    Se revalidan los datos: llegan como campos ocultos del paso anterior, y
    nada impide que alguien los altere antes de enviarlos.
    """
    descuento = _obtener_descuento(pk)
    form = DescuentoNormalEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR,
            {"descuento": descuento, "form": form},
        )

    form.save()

    messages.success(request, f"Se actualizó el descuento {descuento.nombre}.")
    return _volver_al_listado(request)


# ##############################################################################
# BAJA (RF-07)
# ##############################################################################


@login_required
def eliminar_descuento(request, pk):
    """
    Pide confirmación para eliminar un descuento.

    No hay paso de formulario: no hay nada que completar, solo confirmar.
    """
    descuento = _obtener_descuento(pk)

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea eliminar este descuento?",
            "detalle": (
                f"{descuento.nombre} dejará de aplicarse a "
                f"{descuento.producto.nombre}. Esta acción no se puede deshacer."
            ),
            "datos": {}.items(),
            "url_aplicar": reverse("descuentos:aplicar_eliminar_descuento", args=[pk]),
        },
    )


@login_required
@require_POST
def aplicar_eliminar_descuento(request, pk):
    """
    Elimina el descuento de forma definitiva.

    A diferencia de los productos, acá la baja es física y no lógica: un
    descuento no forma parte del historial de ventas por sí mismo. Cuando se
    implemente el registro de ventas, cada venta guardará el monto descontado
    que se aplicó, no una referencia al descuento: así el comprobante conserva
    su información aunque la oferta se elimine después.
    """
    descuento = _obtener_descuento(pk)
    nombre = descuento.nombre

    descuento.delete()

    messages.success(request, f"Se eliminó el descuento {nombre}.")
    return _volver_al_listado(request)


# ##############################################################################
# CAMBIO DE ESTADO (RF-07)
# ##############################################################################


@login_required
@require_POST
def cambiar_estado_descuento(request, pk, activar):
    """
    Activa o desactiva un descuento.

    Una sola vista atiende ambas acciones: son la misma operación con el valor
    invertido, y separarlas en dos duplicaría la búsqueda del registro y el
    manejo de la respuesta.

    NO PIDE CONFIRMACIÓN

    Es la única operación del sistema que se aplica directamente. La razón es
    que es completamente reversible y de efecto inmediato: si alguien desactiva
    por error, el botón de al lado lo revierte. Interponer un diálogo para algo
    así solo agregaría un paso a una acción que el usuario va a repetir seguido
    al armar las promociones de la semana.

    El estado tiene consecuencia real: al registrar una venta, solo se
    consideran los descuentos activos. Uno desactivado deja de aplicarse de
    inmediato, sin necesidad de eliminarlo.
    """
    descuento = _obtener_descuento(pk)

    # Se guarda solo esta columna: el resto del registro no cambia, y limitar
    # la escritura evita pisar una edición hecha en paralelo.
    descuento.activo = activar
    descuento.save(update_fields=["activo", "modificado"])

    accion = "activó" if activar else "desactivó"
    messages.success(request, f"Se {accion} el descuento {descuento.nombre}.")

    return _volver_al_listado(request)


@login_required
def productos_plazo(request, pk):
    """
    Muestra los productos alcanzados por un descuento por plazo.

    Es de solo lectura: nada de lo que aparece se edita desde acá.

    prefetch_related trae las dos relaciones en dos consultas adicionales en
    lugar de una por producto: sin eso, un descuento con veinte productos haría
    veinte consultas al renderizar la tabla.
    """
    descuento = get_object_or_404(
        DescuentoPlazo.objects.prefetch_related("productos_empaquetados", "productos_fraccionados"),
        pk=pk,
    )

    # El precio rebajado se calcula acá y no en el template porque los
    # templates de Django no pueden llamar métodos con argumentos.
    productos = [
        {
            "nombre": producto.nombre,
            "codigo": producto.codigo,
            "precio_venta": producto.precio_venta,
            "precio_rebajado": descuento.precio_rebajado(producto),
        }
        for producto in descuento.productos
    ]

    return render(
        request,
        PLANTILLA_PRODUCTOS_PLAZO,
        {"descuento": descuento, "productos": productos},
    )


def _productos_elegidos(identificadores):
    """
    Recupera los datos de los productos ya agregados a la lista.

    Sirve para volver a dibujar la tabla del formulario cuando este se
    reconstruye: al fallar una validación o al regresar desde la confirmación,
    la selección debe seguir ahí.

    Los identificadores inválidos se descartan en silencio en lugar de fallar:
    acá solo se está rearmando la vista, y el rechazo formal ya lo hace el
    formulario.
    """
    if not identificadores:
        return []

    elegidos = []

    for identificador in identificadores.split(","):
        identificador = identificador.strip()

        if not identificador:
            continue

        try:
            empaquetado, fraccionado = resolver_producto(identificador)
        except ValueError:
            continue

        producto = empaquetado or fraccionado

        if producto is None:
            continue

        elegidos.append(
            {
                "identificador": identificador,
                "nombre": producto.nombre,
                "codigo": producto.codigo,
            }
        )

    return elegidos


def _contexto_plazo(form):
    """
    Contexto del modal de alta de plazo.

    Se factoriza porque los tres pasos del flujo pueden devolver este mismo
    formulario: el primero para mostrarlo, y los otros dos si la validación
    falla.
    """
    # Los productos se leen del valor crudo del campo y no de cleaned_data:
    # cuando el formulario trae errores, cleaned_data puede no incluirlo, y la
    # lista igual debe seguir visible.
    identificadores = form.data.get("productos", "") if form.is_bound else ""

    return {
        "form": form,
        "elegidos": _productos_elegidos(identificadores),
    }


def _contexto_editar_plazo(descuento, form):
    """
    Contexto del modal de edición de plazo.

    Se factoriza porque los tres pasos del flujo pueden devolver este mismo
    formulario: el primero para mostrarlo, y los otros dos si la validación
    falla.

    Los productos se leen del valor del campo y no de las relaciones del
    modelo: si el usuario agregó o quitó alguno y la validación falló por otro
    motivo, la lista debe reflejar lo que él dejó en pantalla y no lo que sigue
    guardado en la base.

    En el primer paso ese valor viene del initial que precarga el formulario,
    así que el resultado es el mismo.
    """
    if form.is_bound:
        identificadores = form.data.get("productos", "")
    else:
        identificadores = form.fields["productos"].initial or ""

    return {
        "descuento": descuento,
        "form": form,
        "elegidos": _productos_elegidos(identificadores),
    }


@login_required
def agregar_plazo(request):
    """Muestra el formulario de alta vacío (paso 1)."""
    return render(request, PLANTILLA_ALTA_PLAZO, _contexto_plazo(DescuentoPlazoForm()))


@login_required
@require_POST
def confirmar_plazo(request):
    """
    Valida los datos y pide confirmación (paso 2).

    Si la validación falla se vuelve a mostrar el formulario con los errores,
    conservando tanto los campos como los productos ya agregados.
    """
    form = DescuentoPlazoForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_PLAZO, _contexto_plazo(form))

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}
    elegidos = _productos_elegidos(datos["productos"])

    # form.instance ya tiene los días y meses aplicados en memoria, así que sus
    # propiedades de fecha reflejan lo cargado sin necesidad de guardarlo.

    dia_i, mes_i = form.cleaned_data["fecha_inicio"]
    dia_f, mes_f = form.cleaned_data["fecha_fin"]

    detalle = (
        f"El descuento del {form.cleaned_data['porcentaje']}% regirá "
        f"del {dia_i:02d}/{mes_i:02d} al {dia_f:02d}/{mes_f:02d} "
        f"de cada año, sobre {len(elegidos)} "
        f"producto{'s' if len(elegidos) != 1 else ''}."
    )

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro de que desea crear este plazo de descuento?",
            "detalle": detalle,
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_plazo"),
            "url_volver": reverse("descuentos:volver_plazo"),
        },
    )


@login_required
@require_POST
def volver_plazo(request):
    """
    Regresa al formulario conservando lo que el usuario había cargado.

    Es lo que hace el botón Cancelar de la confirmación. Volver al listado
    obligaría a rearmar la lista de productos entera por corregir una fecha.
    """
    return render(request, PLANTILLA_ALTA_PLAZO, _contexto_plazo(DescuentoPlazoForm(request.POST)))


@login_required
@require_POST
def aplicar_plazo(request):
    """
    Da de alta el plazo de descuento (paso 3).

    Se revalidan los datos: llegan como campos ocultos del paso anterior, y
    nada impide que alguien los altere antes de enviarlos. Esa revalidación
    detecta además si alguno de los productos elegidos fue dado de baja
    mientras tanto.
    """
    form = DescuentoPlazoForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_PLAZO, _contexto_plazo(form))

    descuento = form.save()

    messages.success(
        request,
        f"Se creó el plazo {descuento.nombre} sobre " f"{descuento.cantidad_productos} productos.",
    )
    return _redirigir_al_listado("plazo")


@login_required
def buscar_producto_plazo(request):
    """
    Busca productos para el selector múltiple del alta por plazo.

    Es una vista aparte de buscar_producto_descuento aunque la consulta sea
    idéntica: cada pantalla necesita un fragmento distinto.

    En el descuento normal, cada resultado lleva su propio botón que lo asigna
    de inmediato, porque el descuento recae sobre un único producto. Acá se
    arma una lista, así que el resultado solo se resalta y es el botón de al
    lado del buscador el que lo incorpora.

    Compartir la vista obligaría a que el fragmento adivinara desde qué
    pantalla se lo pidió, que es más frágil que tener dos rutas explícitas.
    """
    termino = request.GET.get("busqueda", "").strip()

    return render(
        request,
        PLANTILLA_SUGERENCIAS,
        {"productos": buscar_productos(termino), "termino": termino},
    )


def _obtener_plazo(pk):
    """
    Recupera un descuento por plazo por su clave primaria.

    prefetch_related trae las dos relaciones de productos en dos consultas
    adicionales en lugar de una por producto: los mensajes de confirmación
    informan cuántos productos alcanza el descuento, y sin esto contarlos
    costaría una consulta por cada uno.
    """
    return get_object_or_404(
        DescuentoPlazo.objects.prefetch_related("productos_empaquetados", "productos_fraccionados"),
        pk=pk,
    )


# ##############################################################################
# EDICIÓN (RF-08)
# ##############################################################################


@login_required
def editar_plazo(request, pk):
    """Muestra el formulario de edición con los valores actuales (paso 1)."""
    descuento = _obtener_plazo(pk)

    return render(
        request,
        PLANTILLA_EDITAR_PLAZO,
        _contexto_editar_plazo(descuento, DescuentoPlazoEditarForm(instance=descuento)),
    )


@login_required
@require_POST
def confirmar_editar_plazo(request, pk):
    """
    Valida los datos y pide confirmación (paso 2).

    El detalle resume lo que va a quedar vigente: el porcentaje, el rango de
    fechas y cuántos productos alcanza. Ver los tres juntos permite advertir un
    dato mal cargado antes de que el descuento entre en vigencia.
    """
    descuento = _obtener_plazo(pk)
    form = DescuentoPlazoEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR_PLAZO,
            _contexto_editar_plazo(descuento, form),
        )

    dia_i, mes_i = form.cleaned_data["fecha_inicio"]
    dia_f, mes_f = form.cleaned_data["fecha_fin"]
    cantidad = len(form.empaquetados) + len(form.fraccionados)

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea modificar este plazo de descuento?",
            "detalle": (
                f"El descuento del {form.cleaned_data['porcentaje']}% regirá "
                f"del {dia_i:02d}/{mes_i:02d} al {dia_f:02d}/{mes_f:02d} "
                f"de cada año, sobre {cantidad} "
                f"producto{'s' if cantidad != 1 else ''}."
            ),
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_editar_plazo", args=[pk]),
            "url_volver": reverse("descuentos:volver_editar_plazo", args=[pk]),
        },
    )


@login_required
@require_POST
def volver_editar_plazo(request, pk):
    """
    Regresa al formulario conservando lo que el usuario había cargado.

    Es lo que hace el botón Cancelar de la confirmación.
    """
    descuento = _obtener_plazo(pk)

    return render(
        request,
        PLANTILLA_EDITAR_PLAZO,
        _contexto_editar_plazo(
            descuento, DescuentoPlazoEditarForm(request.POST, instance=descuento)
        ),
    )


@login_required
@require_POST
def aplicar_editar_plazo(request, pk):
    """
    Guarda los cambios del plazo (paso 3).

    Se revalidan los datos: llegan como campos ocultos del paso anterior, y
    nada impide que alguien los altere antes de enviarlos.

    La lista de productos no se toca: este formulario solo edita los campos
    simples del descuento.
    """
    descuento = _obtener_plazo(pk)
    form = DescuentoPlazoEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR_PLAZO,
            _contexto_editar_plazo(descuento, form),
        )

    form.save()

    messages.success(request, f"Se actualizó el plazo {descuento.nombre}.")
    return _volver_al_listado(request)


# ##############################################################################
# BAJA (RF-08)
# ##############################################################################


@login_required
def eliminar_plazo(request, pk):
    """
    Pide confirmación para eliminar un plazo de descuento.

    No hay paso de formulario: no hay nada que completar, solo confirmar. El
    mensaje informa cuántos productos dejarán de tener el descuento, que es el
    efecto que conviene advertir antes de borrar.
    """
    descuento = _obtener_plazo(pk)
    cantidad = descuento.cantidad_productos

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea eliminar este plazo de descuento?",
            "detalle": (
                f"{descuento.nombre} dejará de aplicarse a {cantidad} "
                f"producto{'s' if cantidad != 1 else ''}. "
                f"Esta acción no se puede deshacer."
            ),
            "datos": {}.items(),
            "url_aplicar": reverse("descuentos:aplicar_eliminar_plazo", args=[pk]),
        },
    )


@login_required
@require_POST
def aplicar_eliminar_plazo(request, pk):
    """
    Elimina el plazo de forma definitiva.

    Las relaciones de muchos a muchos se limpian solas: Django borra las filas
    de la tabla intermedia al eliminar el registro. Los productos en sí no se
    tocan, solo dejan de tener este descuento asociado.
    """
    descuento = _obtener_plazo(pk)
    nombre = descuento.nombre

    descuento.delete()

    messages.success(request, f"Se eliminó el plazo {nombre}.")
    return _volver_al_listado(request)


# ##############################################################################
# CAMBIO DE ESTADO (RF-08)
# ##############################################################################


@login_required
@require_POST
def cambiar_estado_plazo(request, pk, activar):
    """
    Activa o desactiva un plazo de descuento.

    Una sola vista atiende ambas acciones: son la misma operación con el valor
    invertido, y separarlas duplicaría la búsqueda del registro y el manejo de
    la respuesta.

    NO PIDE CONFIRMACIÓN

    Igual que en los descuentos normales: es completamente reversible y de
    efecto inmediato, así que interponer un diálogo solo agregaría un paso a
    una acción que se repite seguido al armar las promociones de la temporada.

    EFECTO DEL ESTADO

    Un plazo desactivado deja de aplicar su descuento aunque la fecha caiga
    dentro del rango. Eso se refleja en dos lugares: el indicador de la columna
    de duración pasa a gris y deja de pulsar, y al registrar una venta el
    descuento ya no se considera.

    Esa distinción entre "activo" y "aplicándose" es la que aclara el aviso de
    la columna Estado: un plazo puede estar activo y no estar rigiendo, si la
    fecha de hoy está fuera de su rango.
    """
    descuento = _obtener_plazo(pk)

    # Se guarda solo esta columna: el resto del registro no cambia, y limitar
    # la escritura evita pisar una edición hecha en paralelo.
    descuento.activo = activar
    descuento.save(update_fields=["activo", "modificado"])

    accion = "activó" if activar else "desactivó"
    messages.success(request, f"Se {accion} el plazo {descuento.nombre}.")

    return _volver_al_listado(request)


def _lotes_cargados(crudo):
    """
    Recupera los lotes que el usuario ya agregó, para volver a dibujarlos.

    Sirve cuando el formulario se reconstruye: al fallar una validación o al
    regresar desde la confirmación, la lista debe seguir ahí.

    Los lotes mal formados se descartan en silencio en lugar de fallar: acá
    solo se está rearmando la vista, y el rechazo formal ya lo hace el
    formulario.
    """
    if not crudo:
        return []

    try:
        datos = json.loads(crudo)
    except (json.JSONDecodeError, TypeError):
        return []

    if not isinstance(datos, list):
        return []

    lotes = []

    for entrada in datos:
        if not isinstance(entrada, dict):
            continue

        try:
            fecha = datetime.strptime(entrada.get("fecha", ""), "%Y-%m-%d").date()
            cantidad = int(entrada.get("cantidad", 0))
        except (ValueError, TypeError):
            continue

        lotes.append(
            {
                # El valor ISO se conserva para reconstruir el JSON desde el
                # navegador; el formateado es solo para mostrar.
                "fecha_iso": entrada["fecha"],
                "fecha_texto": f"{fecha:%d/%m/%Y}",
                "cantidad": cantidad,
            }
        )

    return lotes


def _contexto_expiracion(form):
    """
    Contexto del modal de alta por expiración.

    Se factoriza porque los tres pasos del flujo pueden devolver este mismo
    formulario: el primero para mostrarlo, y los otros dos si la validación
    falla.

    Tanto el producto como los lotes se leen del valor crudo de sus campos y no
    de cleaned_data: cuando el formulario trae errores, cleaned_data puede no
    incluirlos, y ambos deben seguir visibles.
    """
    identificador = form.data.get("producto", "") if form.is_bound else ""
    lotes = form.data.get("lotes", "") if form.is_bound else ""

    return {
        "form": form,
        "seleccionado": _producto_seleccionado(identificador),
        "lotes": _lotes_cargados(lotes),
    }


@login_required
def agregar_expiracion(request):
    """Muestra el formulario de alta vacío (paso 1)."""
    return render(
        request,
        PLANTILLA_ALTA_EXPIRACION,
        _contexto_expiracion(DescuentoExpiracionForm()),
    )


@login_required
def buscar_producto_expirable(request):
    """
    Busca productos que pueden asociarse a un descuento por expiración.

    Es una vista aparte de las otras búsquedas porque el conjunto de candidatos
    es distinto: solo productos que vencen y que no tengan ya un descuento de
    este tipo. Compartirla obligaría a pasar el filtro como parámetro, y un
    parámetro de la URL puede alterarse.
    """
    termino = request.GET.get("busqueda", "").strip()

    return render(
        request,
        PLANTILLA_SUGERENCIAS_EXP,
        {"productos": buscar_productos_expirables(termino), "termino": termino},
    )


@login_required
@require_POST
def confirmar_expiracion(request):
    """
    Valida los datos y pide confirmación (paso 2).

    El detalle informa si el descuento va a quedar operativo: sin lotes
    cargados no puede aplicarse, y conviene advertirlo antes de crearlo y no
    después de esperar en vano a que se active.
    """
    form = DescuentoExpiracionForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_EXPIRACION, _contexto_expiracion(form))

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}
    cantidad_lotes = len(form.lotes_validados)

    detalle = (
        f"El descuento del {form.cleaned_data['porcentaje']}% se aplicará a "
        f"{form.instance.producto.nombre} cuando a un lote le falten "
        f"{form.cleaned_data['dias_anticipacion']} días o menos para vencer."
    )

    if cantidad_lotes == 0:
        detalle += (
            " Sin lotes cargados, el descuento figurará inactivo hasta que "
            "se le agregue al menos uno."
        )
    else:
        detalle += f" Se cargarán {cantidad_lotes} " f"lote{'s' if cantidad_lotes != 1 else ''}."

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro de que desea crear este descuento?",
            "detalle": detalle,
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_expiracion"),
            "url_volver": reverse("descuentos:volver_expiracion"),
        },
    )


@login_required
@require_POST
def volver_expiracion(request):
    """
    Regresa al formulario conservando lo que el usuario había cargado.

    Es lo que hace el botón Cancelar de la confirmación. Volver al listado
    obligaría a rearmar los lotes uno por uno por corregir un porcentaje.
    """
    return render(
        request,
        PLANTILLA_ALTA_EXPIRACION,
        _contexto_expiracion(DescuentoExpiracionForm(request.POST)),
    )


@login_required
@require_POST
def aplicar_expiracion(request):
    """
    Da de alta el descuento con sus lotes (paso 3).

    Se revalidan los datos: llegan como campos ocultos del paso anterior, y
    nada impide que alguien los altere antes de enviarlos. Esa revalidación
    detecta además si otro usuario creó un descuento sobre el mismo producto
    mientras tanto.
    """
    form = DescuentoExpiracionForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA_EXPIRACION, _contexto_expiracion(form))

    descuento = form.save()

    messages.success(
        request,
        f"Se creó el descuento {descuento.nombre} sobre " f"{descuento.producto.nombre}.",
    )
    return _redirigir_al_listado("expiracion")


def _obtener_expiracion(pk):
    """
    Recupera un descuento por expiración por su clave primaria.

    select_related trae el producto en la misma consulta y prefetch_related los
    lotes en una segunda: los mensajes de confirmación necesitan el nombre del
    producto y la cantidad de lotes, y sin esto cada uno costaría una consulta
    aparte.
    """
    return get_object_or_404(
        DescuentoExpiracion.objects.select_related(
            "producto_empaquetado", "producto_fraccionado"
        ).prefetch_related("lotes"),
        pk=pk,
    )


# ##############################################################################
# EDICIÓN (RF-09)
# ##############################################################################


@login_required
def editar_expiracion(request, pk):
    """Muestra el formulario de edición con los valores actuales (paso 1)."""
    descuento = _obtener_expiracion(pk)

    return render(
        request,
        PLANTILLA_EDITAR_EXPIRACION,
        {
            "descuento": descuento,
            "form": DescuentoExpiracionEditarForm(instance=descuento),
        },
    )


@login_required
@require_POST
def confirmar_editar_expiracion(request, pk):
    """
    Valida los datos y pide confirmación (paso 2).

    El detalle resume lo que va a quedar vigente: el porcentaje, la ventana de
    anticipación y sobre qué producto. Ver los tres juntos permite advertir un
    dato mal cargado antes de que el descuento empiece a aplicarse.
    """
    descuento = _obtener_expiracion(pk)
    form = DescuentoExpiracionEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR_EXPIRACION,
            {"descuento": descuento, "form": form},
        )

    datos = {campo: request.POST.get(campo, "") for campo in form.fields}

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea modificar este descuento?",
            "detalle": (
                f"El descuento del {form.cleaned_data['porcentaje']}% se "
                f"aplicará a {descuento.producto.nombre} cuando a un lote le "
                f"falten {form.cleaned_data['dias_anticipacion']} días o menos "
                f"para vencer."
            ),
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_editar_expiracion", args=[pk]),
            "url_volver": reverse("descuentos:volver_editar_expiracion", args=[pk]),
        },
    )


@login_required
@require_POST
def volver_editar_expiracion(request, pk):
    """
    Regresa al formulario conservando lo que el usuario había cargado.

    Es lo que hace el botón Cancelar de la confirmación.
    """
    descuento = _obtener_expiracion(pk)

    return render(
        request,
        PLANTILLA_EDITAR_EXPIRACION,
        {
            "descuento": descuento,
            "form": DescuentoExpiracionEditarForm(request.POST, instance=descuento),
        },
    )


@login_required
@require_POST
def aplicar_editar_expiracion(request, pk):
    """
    Guarda los cambios del descuento (paso 3).

    Se revalidan los datos: llegan como campos ocultos del paso anterior, y
    nada impide que alguien los altere antes de enviarlos.

    Ni el producto ni los lotes se tocan: este formulario solo edita los campos
    simples del descuento.
    """
    descuento = _obtener_expiracion(pk)
    form = DescuentoExpiracionEditarForm(request.POST, instance=descuento)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_EDITAR_EXPIRACION,
            {"descuento": descuento, "form": form},
        )

    form.save()

    messages.success(request, f"Se actualizó el descuento {descuento.nombre}.")
    return _volver_al_listado(request)


# ##############################################################################
# BAJA (RF-09)
# ##############################################################################


@login_required
def eliminar_expiracion(request, pk):
    """
    Pide confirmación para eliminar un descuento por expiración.

    No hay paso de formulario: no hay nada que completar, solo confirmar.

    El mensaje informa cuántos lotes se van a perder, que es el efecto menos
    evidente de la operación: el descuento se ve en pantalla, pero los lotes
    que registran las fechas de vencimiento están un nivel más abajo.
    """
    descuento = _obtener_expiracion(pk)
    cantidad = descuento.cantidad_lotes

    detalle = f"{descuento.nombre} dejará de aplicarse a " f"{descuento.producto.nombre}."

    if cantidad:
        detalle += (
            f" También se eliminarán sus {cantidad} "
            f"lote{'s' if cantidad != 1 else ''} con las fechas de vencimiento "
            f"registradas."
        )

    detalle += " Esta acción no se puede deshacer."

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea eliminar este descuento?",
            "detalle": detalle,
            "datos": {}.items(),
            "url_aplicar": reverse("descuentos:aplicar_eliminar_expiracion", args=[pk]),
        },
    )


@login_required
@require_POST
def aplicar_eliminar_expiracion(request, pk):
    """
    Elimina el descuento y sus lotes de forma definitiva.

    Los lotes se borran solos: su clave foránea tiene on_delete=CASCADE, porque
    un lote no significa nada fuera del descuento que lo agrupa.

    El producto en sí no se toca. Solo pierde su descuento por expiración, lo
    que lo deja disponible para recibir uno nuevo.
    """
    descuento = _obtener_expiracion(pk)
    nombre = descuento.nombre

    descuento.delete()

    messages.success(request, f"Se eliminó el descuento {nombre}.")
    return _volver_al_listado(request)


def _contexto_lotes(descuento, form):
    """
    Contexto del modal de gestión de lotes.

    Se factoriza porque los tres pasos del flujo pueden devolver este mismo
    formulario: el primero para mostrarlo, y los otros dos si la validación
    falla.

    Los lotes se leen del valor del campo y no de las relaciones del modelo: si
    el usuario agregó o quitó alguno y la validación falló por otro motivo, la
    lista debe reflejar lo que él dejó en pantalla y no lo que sigue guardado.
    """
    if form.is_bound:
        crudo = form.data.get("lotes", "")
    else:
        crudo = form.fields["lotes"].initial or ""

    producto = descuento.producto

    return {
        "descuento": descuento,
        "form": form,
        "lotes": _lotes_cargados(crudo),
        # El stock permite que el navegador impida cargar lotes por encima de
        # lo que hay. Es una comodidad: la verificación real la hace el
        # formulario del lado del servidor.
        "stock_producto": int(producto.cantidad_stock) if producto else 0,
    }


@login_required
def gestionar_lotes(request, pk):
    """
    Muestra la pantalla de gestión de lotes (paso 1).

    Los lotes vencidos se eliminan antes de mostrarla: no representan
    mercadería vendible, y dejarlos a la vista invitaría a operar sobre algo que
    ya debería haberse retirado del estante.
    """
    descuento = _obtener_expiracion(pk)
    descuento.limpiar_lotes_vencidos()

    return render(
        request,
        PLANTILLA_LOTES,
        _contexto_lotes(descuento, LotesForm(descuento=descuento)),
    )


@login_required
@require_POST
def confirmar_lotes(request, pk):
    """
    Valida los lotes y pide confirmación (paso 2).

    El detalle informa el efecto sobre el estado del descuento: quedarse sin
    lotes lo desactiva, y conviene advertirlo antes y no descubrirlo al ver la
    fila cambiada en el listado.
    """
    descuento = _obtener_expiracion(pk)
    form = LotesForm(request.POST, descuento=descuento)

    if not form.is_valid():
        return render(request, PLANTILLA_LOTES, _contexto_lotes(descuento, form))

    cantidad = len(form.lotes_validados)
    unidades = sum(lote["cantidad"] for lote in form.lotes_validados)

    if cantidad == 0:
        detalle = (
            f"{descuento.nombre} quedará sin lotes y pasará a estado inactivo: "
            f"sin fechas de vencimiento no hay nada contra lo cual comparar."
        )
    else:
        detalle = (
            f"{descuento.nombre} quedará con {cantidad} "
            f"lote{'s' if cantidad != 1 else ''}, que suman {unidades} "
            f"unidades de {descuento.producto.nombre}."
        )

    datos = {"lotes": request.POST.get("lotes", "")}

    return render(
        request,
        PLANTILLA_CONFIRMAR_ACCION,
        {
            "mensaje": "¿Está seguro que desea guardar estos lotes?",
            "detalle": detalle,
            "datos": datos.items(),
            "url_aplicar": reverse("descuentos:aplicar_lotes", args=[pk]),
            "url_volver": reverse("descuentos:volver_lotes", args=[pk]),
        },
    )


@login_required
@require_POST
def volver_lotes(request, pk):
    """
    Regresa a la pantalla de lotes conservando lo cargado.

    Es lo que hace el botón Cancelar de la confirmación. Volver al listado
    obligaría a rearmar los lotes uno por uno.
    """
    descuento = _obtener_expiracion(pk)

    return render(
        request,
        PLANTILLA_LOTES,
        _contexto_lotes(descuento, LotesForm(request.POST, descuento=descuento)),
    )


@login_required
@require_POST
def aplicar_lotes(request, pk):
    """
    Guarda los lotes del descuento (paso 3).

    Se revalidan: llegan como campo oculto del paso anterior, y nada impide que
    alguien los altere antes de enviarlos. Esa revalidación detecta además si el
    stock del producto cambió mientras tanto, dejando los lotes por encima de lo
    disponible.
    """
    descuento = _obtener_expiracion(pk)
    form = LotesForm(request.POST, descuento=descuento)

    if not form.is_valid():
        return render(request, PLANTILLA_LOTES, _contexto_lotes(descuento, form))

    form.guardar()

    cantidad = len(form.lotes_validados)
    messages.success(
        request,
        f"Se guardaron {cantidad} lote{'s' if cantidad != 1 else ''} " f"para {descuento.nombre}.",
    )
    return _volver_al_listado(request)
