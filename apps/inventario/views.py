"""
Vistas del módulo de Inventario — Gestión Gama.
"""

from decimal import Decimal  # noqa
from functools import wraps  # noqa

from django.contrib import messages  # noqa
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction  # noqa
from django.http import Http404, HttpResponse, HttpResponseForbidden  # noqa
from django.shortcuts import get_object_or_404, redirect, render  # noqa
from django.urls import reverse  # noqa
from django.views.decorators.http import require_POST  # noqa

from .forms import (
    CategoriaForm,
    ConfirmacionForm,
    FormulaForm,
    ProductoEmpaquetadoForm,
    ProductoFraccionadoForm,
    UmbralForm,
    ProductoEmpaquetadoAltaForm,
    FraccionarForm,
)

# noqa
from .models import (
    CategoriaProducto,
    FormulaCalculo,
    ProductoBase,
    ProductoEmpaquetado,
    ProductoFraccionado,
    formatear_decimal,
)

# Cantidad de productos por página. Se pagina en lugar de traer todo el
# inventario de una vez porque el RNF-09 exige tiempos de respuesta por debajo
# de 5 segundos, y una tabla con cientos de filas degrada tanto la consulta como
# el renderizado en el navegador.
PRODUCTOS_POR_PAGINA = 15

# Pantalla completa y fragmento de la tabla. La vista devuelve uno u otro según
# de dónde venga la petición.
PLANTILLA_COMPLETA = "inventario/inventario.html"
PLANTILLA_FRAGMENTO = "inventario/partials/_tabla_productos.html"
PLANTILLA_MODAL_CATEGORIAS = "inventario/partials/_modal_categorias.html"
PLANTILLA_LISTA_CATEGORIAS = "inventario/partials/_lista_categorias.html"
PLANTILLA_ERROR_CATEGORIA = "inventario/partials/_modal_categoria_error.html"
PLANTILLA_ALTA = "inventario/partials/_modal_agregar_producto.html"
PLANTILLA_FRACCIONAR = "inventario/partials/_modal_fraccionar.html"

TIPOS = {
    "empaquetado": {
        "modelo": ProductoEmpaquetado,
        "form": ProductoEmpaquetadoForm,
        "etiqueta": "empaquetado",
        "plantilla": "inventario/partials/_modal_producto_empaquetado.html",
    },
    "fraccionado": {
        "modelo": ProductoFraccionado,
        "form": ProductoFraccionadoForm,
        "etiqueta": "fraccionado",
        "plantilla": "inventario/partials/_modal_producto_fraccionado.html",
    },
}

PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar_accion.html"
PLANTILLA_UMBRAL = "inventario/partials/_modal_umbral.html"
PLANTILLA_TIPO = "inventario/partials/_modal_tipo_producto.html"


def _aplicar_filtros(queryset, filtros):
    """
    Aplica los filtros comunes a un queryset de productos.

    Se factoriza en una función aparte porque la lógica es idéntica para
    empaquetados y fraccionados: ambos modelos heredan los mismos campos de
    ProductoBase. Duplicarla abriría la puerta a que un filtro se corrija en un
    tipo y no en el otro.
    """
    if filtros["marca"]:
        queryset = queryset.filter(marca=filtros["marca"])
    if filtros["modelo"]:
        queryset = queryset.filter(modelo=filtros["modelo"])
    if filtros["categoria"].isdigit():
        queryset = queryset.filter(categoria_id=filtros["categoria"])
    if filtros["tamano"]:
        queryset = queryset.filter(tamano=filtros["tamano"])

    # El estado es un campo indexado en la base, por lo que filtrar por él es
    # una consulta directa. Esa es una de las ventajas de haberlo almacenado en
    # lugar de calcularlo al vuelo (RF-03).
    if filtros["estado"] in ProductoBase.Estado.values:
        queryset = queryset.filter(estado=filtros["estado"])

    # icontains hace una coincidencia parcial e insensible a mayúsculas, que es
    # lo que espera alguien buscando en un mostrador: escribir "marti" debe
    # encontrar "Martillo carpintero 500 g".
    if filtros["q"]:
        if filtros["campo"] == "codigo":
            queryset = queryset.filter(codigo__icontains=filtros["q"])
        else:
            queryset = queryset.filter(nombre__icontains=filtros["q"])

    return queryset


def _querystring_sin_pagina(request):
    """
    Devuelve los parámetros GET actuales sin el número de página.

    Se usa para construir los enlaces de paginación conservando los filtros
    aplicados, sin que queden dos parámetros "page" en la misma URL.
    """
    parametros = request.GET.copy()
    parametros.pop("page", None)
    return parametros.urlencode()


def bloquear_durante_recalculo(vista):
    """
    Impide operar sobre productos mientras se recalculan los precios (CU-09).

    Se aplica a toda vista que cree, modifique o consuma productos: altas,
    bajas, fraccionamientos, ventas y pedidos. Sin este bloqueo, una venta
    registrada a mitad del proceso tomaría el precio viejo de unos productos y
    el nuevo de otros, dejando un comprobante con montos inconsistentes.

    El usuario que ejecuta el recálculo queda excluido: es quien está esperando
    el resultado y debe poder seguir viendo el sistema.

    Uso:
        @login_required
        @bloquear_durante_recalculo
        def registrar_venta(request):
            ...
    """

    @wraps(vista)
    def envoltorio(request, *args, **kwargs):
        formula = FormulaCalculo.obtener()

        if formula.recalculo_activo and formula.recalculo_usuario_id != request.user.pk:
            mensaje = (
                "El sistema está recalculando los precios de venta. "
                "Aguarde unos instantes antes de operar con productos."
            )

            # Ante una petición de HTMX se devuelve el mensaje como fragmento,
            # para que aparezca en pantalla sin recargar. En una navegación
            # normal se redirige al inventario con el aviso.
            if getattr(request, "htmx", False):
                return HttpResponse(f'<div class="aviso-bloqueo">{mensaje}</div>', status=409)

            messages.warning(request, mensaje)
            return redirect("inventario:inventario")

        return vista(request, *args, **kwargs)

    return envoltorio


@login_required
def inventario(request):
    """
    Pantalla principal del inventario (CU-07: Consultar inventario).

    Recupera los productos empaquetados y fraccionados aplicando los filtros que
    llegan por GET, los combina, los pagina y los entrega al template.

    Filtros soportados (RF-05):
        tipo       - todos / empaquetado / fraccionado
        marca      - coincidencia exacta
        modelo     - coincidencia exacta
        categoria  - coincidencia exacta
        tamano     - coincidencia exacta
        estado     - sin_stock / bajo_stock / stock_ideal
        q          - texto libre
        campo      - sobre qué campo buscar: nombre o codigo

    RESPUESTA SEGÚN EL ORIGEN DE LA PETICIÓN

    La vista atiende dos casos con el mismo código:

      - Carga normal de la pantalla -> devuelve el template completo.
      - Petición de HTMX (al filtrar, buscar o cambiar de página) -> devuelve
        solo el fragmento de la tabla, que el navegador inserta en lugar del
        anterior sin recargar la página.

    Se distingue con request.htmx, que provee el middleware de django-htmx
    leyendo la cabecera HX-Request. Resolverlo en una sola vista y no en dos
    evita duplicar toda la lógica de filtrado.

    Los filtros viajan por GET y no por POST de forma deliberada: así el estado
    de la búsqueda queda en la URL, y el usuario puede guardarla, compartirla o
    recargar la página sin perder lo que había filtrado.
    """

    # ---- Lectura de los parámetros ----
    # .strip() elimina espacios accidentales al inicio o final, que de otro modo
    # harían fallar una coincidencia exacta.
    filtros = {
        "tipo": request.GET.get("tipo", "todos"),
        "marca": request.GET.get("marca", "").strip(),
        "modelo": request.GET.get("modelo", "").strip(),
        "categoria": request.GET.get("categoria", "").strip(),
        "tamano": request.GET.get("tamano", "").strip(),
        "estado": request.GET.get("estado", "").strip(),
        "q": request.GET.get("q", "").strip(),
        "campo": request.GET.get("campo", "nombre"),
    }

    tipo = filtros["tipo"]

    empaquetados = []
    fraccionados = []

    # Solo productos activos: los dados de baja (soft delete) siguen en la base
    # para no romper el historial de ventas, pero no deben aparecer en pantalla.
    if tipo in ("todos", "empaquetado"):
        empaquetados = _aplicar_filtros(
            ProductoEmpaquetado.objects.filter(activo=True),
            filtros,
        )

    if tipo in ("todos", "fraccionado"):
        # select_related trae el paquete de origen en la misma consulta. Sin
        # esto, el template haría una consulta adicional por cada fraccionado al
        # acceder a los datos del paquete (problema N+1).
        fraccionados = _aplicar_filtros(
            ProductoFraccionado.objects.filter(activo=True).select_related("paquete_origen"),
            filtros,
        )

    # ---- Combinación de ambos tipos ----
    #
    # Son dos modelos distintos con tablas separadas, así que no se pueden unir
    # en un único queryset. Se materializan en listas de Python y se ordenan por
    # nombre para que la tabla se lea de forma continua.
    #
    # La contrapartida es que la paginación deja de ocurrir en la base de datos:
    # se traen todos los productos que coinciden con los filtros y se recorta en
    # memoria. Para el volumen de una ferretería (cientos de productos, no
    # millones) el costo es despreciable, y a cambio se evita la complejidad de
    # una unión SQL entre dos tablas con columnas distintas.
    productos = list(empaquetados) + list(fraccionados)
    productos.sort(key=lambda p: p.nombre.lower())

    total_resultados = len(productos)

    # ---- Paginación ----
    paginador = Paginator(productos, PRODUCTOS_POR_PAGINA)
    # get_page() maneja por sí solo los casos borde: número inválido, página
    # fuera de rango o parámetro ausente. Nunca lanza excepción.
    pagina = paginador.get_page(request.GET.get("page"))

    # El rango de páginas se calcula acá y no en el template porque los
    # templates de Django no permiten llamar métodos con argumentos: solo
    # acceden a atributos o a métodos sin parámetros.
    rango_paginas = paginador.get_elided_page_range(pagina.number, on_each_side=1, on_ends=1)

    contexto = {
        "productos": pagina,
        "pagina": pagina,
        "rango_paginas": rango_paginas,
        "elipsis": paginador.ELLIPSIS,
        "total_resultados": total_resultados,
        # Los filtros aplicados se devuelven al template para que los controles
        # conserven lo que el usuario había seleccionado tras recargar.
        "filtros": filtros,
        "querystring": _querystring_sin_pagina(request),
    }

    # ---- Respuesta parcial para HTMX ----
    #
    # Se corta acá antes de construir las opciones de los desplegables: esos
    # datos solo los usa la pantalla completa, y calcularlos en cada tecla
    # escrita en el buscador sería trabajo desperdiciado.
    if request.htmx:
        return render(request, PLANTILLA_FRAGMENTO, contexto)

    # ---- Opciones de los desplegables ----
    # Se construyen a partir de los valores que realmente existen en el
    # inventario, para no ofrecer filtros que devolverían cero resultados.
    base_e = ProductoEmpaquetado.objects.filter(activo=True)
    base_f = ProductoFraccionado.objects.filter(activo=True)

    def _valores_unicos(campo):
        """Devuelve los valores distintos de un campo en ambos modelos."""
        valores = set(base_e.exclude(**{campo: ""}).values_list(campo, flat=True))
        valores |= set(base_f.exclude(**{campo: ""}).values_list(campo, flat=True))
        return sorted(valores)

    contexto.update(
        {
            "marcas": _valores_unicos("marca"),
            "modelos": _valores_unicos("modelo"),
            "categorias": CategoriaProducto.objects.all(),
            "tamanos": _valores_unicos("tamano"),
            # Las opciones de estado salen del propio modelo: si mañana se
            # agrega un estado nuevo, el desplegable lo incorpora sin tocar
            # la vista.
            "estados": ProductoBase.Estado.choices,
            # Fórmula vigente, para mostrarla en el panel superior (CU-08).
            "formula": FormulaCalculo.obtener(),
        }
    )

    return render(request, PLANTILLA_COMPLETA, contexto)


# ##############################################################################
# FLUJO DE MODIFICACIÓN DE LA FÓRMULA (CU-09)
#
# El flujo tiene tres pasos, cada uno con su vista:
#
#   1. modificar_formula   muestra el formulario con los porcentajes actuales
#   2. confirmar_formula   valida los porcentajes y pide la contraseña
#   3. aplicar_formula     verifica la contraseña, guarda y recalcula
#
# Se separan en tres y no se resuelven en una sola porque cada paso tiene su
# propia validación y su propio punto de retroceso: si la contraseña es
# incorrecta, el usuario debe volver a la confirmación y no perder los
# porcentajes que ya había cargado.
# ##############################################################################


@login_required
def modificar_formula(request):
    """
    Muestra el formulario de modificación de la fórmula (CU-09, paso 1).

    Devuelve solo el fragmento del modal: HTMX lo inserta sobre la pantalla de
    inventario sin recargarla.
    """
    formula = FormulaCalculo.obtener()

    return render(
        request,
        "inventario/partials/_modal_formula.html",
        {"formula": formula, "form": FormulaForm(instance=formula)},
    )


@login_required
@require_POST
def confirmar_formula(request):
    """
    Valida los porcentajes y solicita la confirmación por contraseña
    (CU-09, paso 2).

    Si los valores son inválidos se vuelve a mostrar el primer paso con los
    errores, para que el usuario los corrija sin perder lo que había escrito.
    """
    formula = FormulaCalculo.obtener()
    form = FormulaForm(request.POST, instance=formula)

    if not form.is_valid():
        return render(
            request,
            "inventario/partials/_modal_formula.html",
            {"formula": formula, "form": form},
        )

    # Los porcentajes validados viajan al paso siguiente como campos ocultos.
    # Se prefiere eso a guardarlos en la sesión porque el flujo es de una sola
    # pantalla: mantenerlos en el formulario evita dejar estado colgado si el
    # usuario abandona el proceso a mitad de camino.
    return render(
        request,
        "inventario/partials/_modal_confirmar.html",
        {
            "iva": form.cleaned_data["iva"],
            "ganancia": form.cleaned_data["ganancia"],
            "form": ConfirmacionForm(usuario=request.user),
        },
    )


@login_required
@require_POST
def aplicar_formula(request):
    """
    Verifica la contraseña, guarda la fórmula y recalcula los precios
    (CU-09, paso 3).

    Es la operación más costosa del módulo: recorre todo el inventario
    aplicando la nueva fórmula. Mientras dura, ningún otro usuario puede operar
    con productos (ver bloquear_durante_recalculo).

    La actualización va dentro de una transacción atómica: si algo falla a mitad
    de camino, ningún precio queda modificado. La alternativa —dejar la mitad
    del inventario con la fórmula nueva y la otra mitad con la vieja— sería
    peor que no haber hecho el cambio.
    """
    formula = FormulaCalculo.obtener()

    # Se revalidan los porcentajes: llegan como campos ocultos del paso
    # anterior, y nada impide que alguien los altere antes de enviarlos.
    form_formula = FormulaForm(request.POST, instance=formula)
    form_confirmacion = ConfirmacionForm(request.POST, usuario=request.user)

    if not form_formula.is_valid():
        return render(
            request,
            "inventario/partials/_modal_formula.html",
            {"formula": formula, "form": form_formula},
        )

    if not form_confirmacion.is_valid():
        # Contraseña incorrecta: se vuelve a mostrar la confirmación con el
        # error, conservando los porcentajes ya cargados.
        return render(
            request,
            "inventario/partials/_modal_confirmar.html",
            {
                "iva": request.POST.get("iva"),
                "ganancia": request.POST.get("ganancia"),
                "form": form_confirmacion,
            },
        )

    # ---- Aplicación ----
    formula.iniciar_recalculo(request.user)

    try:
        with transaction.atomic():
            formula = form_formula.save()
            empaquetados, fraccionados = formula.recalcular_todos_los_precios()
    finally:
        # finally y no un simple bloque al final: si el recálculo lanzara una
        # excepción, la bandera quedaría encendida y el sistema bloqueado para
        # todos. Acá se libera pase lo que pase.
        formula.finalizar_recalculo()

    messages.success(
        request,
        f"Fórmula actualizada. Se recalcularon {empaquetados} productos "
        f"empaquetados y {fraccionados} fraccionados.",
    )

    # HX-Redirect le indica a HTMX que haga una navegación completa en lugar de
    # insertar la respuesta como fragmento. Es lo que devuelve al usuario a la
    # pantalla de inventario con los precios ya actualizados.
    respuesta = HttpResponse(status=204)
    respuesta["HX-Redirect"] = reverse("inventario:inventario")
    return respuesta


@login_required
def gestionar_categorias(request):
    """
    Muestra el modal de gestión de categorías.

    Devuelve solo el fragmento: HTMX lo inserta sobre la pantalla de inventario
    sin recargarla.
    """
    return render(
        request,
        PLANTILLA_MODAL_CATEGORIAS,
        {"categorias": CategoriaProducto.objects.all(), "form": CategoriaForm()},
    )


@login_required
@require_POST
def crear_categoria(request):
    """
    Da de alta una categoría y devuelve la lista actualizada.

    Se responde con la lista entera y no solo con el elemento nuevo porque las
    categorías se muestran ordenadas por nombre: insertar el nuevo al final
    rompería ese orden, y calcular su posición desde el navegador duplicaría en
    JavaScript una regla que ya está en el modelo.
    """
    form = CategoriaForm(request.POST)

    if form.is_valid():
        form.save()
        form = CategoriaForm()  # Formulario limpio para la siguiente alta.

    return render(
        request,
        PLANTILLA_LISTA_CATEGORIAS,
        {"categorias": CategoriaProducto.objects.all(), "form": form},
    )


@login_required
@require_POST
def eliminar_categoria(request, pk):
    """
    Elimina una categoría, siempre que ningún producto la tenga asignada.

    Si hay productos usándola, se devuelve un aviso con el listado para que el
    usuario sepa exactamente qué reasignar. La alternativa —un mensaje genérico
    de "no se puede eliminar"— lo dejaría buscando a mano entre todo el
    inventario.

    Solo se consultan los productos empaquetados: la categoría del fraccionado
    no se edita por separado, sino que refleja la de su paquete de origen, así
    que incluirlo duplicaría cada producto en la lista.
    """
    categoria = get_object_or_404(CategoriaProducto, pk=pk)

    productos = categoria.productos_asignados()

    if productos.exists():
        return render(
            request,
            PLANTILLA_ERROR_CATEGORIA,
            {"categoria": categoria, "productos": productos},
        )

    categoria.delete()

    return render(
        request,
        PLANTILLA_LISTA_CATEGORIAS,
        {"categorias": CategoriaProducto.objects.all(), "form": CategoriaForm()},
    )


def _obtener_tipo(tipo):
    """
    Devuelve la configuración del tipo de producto indicado en la URL.

    Lanza 404 ante un valor desconocido: la alternativa —dejar pasar el valor y
    fallar más adelante— produciría un error 500 por algo que en realidad es una
    dirección inexistente.
    """
    if tipo not in TIPOS:
        raise Http404("Tipo de producto desconocido.")
    return TIPOS[tipo]


def _obtener_producto(tipo, pk):
    """
    Recupera un producto activo por tipo y clave primaria.

    Se filtra por activo=True para que un producto dado de baja no pueda
    editarse escribiendo su URL a mano: sigue existiendo en la base por el
    historial de ventas, pero no debe volver a la operación.
    """
    config = _obtener_tipo(tipo)
    return get_object_or_404(config["modelo"], pk=pk, activo=True)


def _redirigir_al_inventario():
    """
    Cierra el modal y recarga la pantalla de inventario.

    HX-Redirect le indica a HTMX que haga una navegación completa en lugar de
    insertar la respuesta como fragmento. Se prefiere a intercambiar solo la
    tabla porque tras una edición pueden cambiar también el contador de
    productos y las opciones de los filtros.

    El 204 significa "sin contenido": la respuesta no trae cuerpo, solo la
    instrucción de redirigir.
    """
    respuesta = HttpResponse(status=204)
    respuesta["HX-Redirect"] = reverse("inventario:inventario")
    return respuesta


def _contexto_confirmacion(mensaje, url_aplicar, datos, detalle=None):
    """
    Arma el contexto del modal de confirmación genérico.

    Un solo template atiende las cinco confirmaciones del módulo. Lo que cambia
    entre ellas es el texto, la URL de destino y los datos que hay que volver a
    enviar; todo eso viaja en el contexto.

    Los datos del formulario se reenvían como campos ocultos en lugar de
    guardarse en la sesión: el flujo es de una sola pantalla, y mantenerlos en
    el formulario evita dejar estado colgado si el usuario abandona el proceso a
    mitad de camino.
    """
    return {
        "mensaje": mensaje,
        "detalle": detalle,
        "url_aplicar": url_aplicar,
        # items() convierte el diccionario en pares clave-valor, que el template
        # recorre para generar un input oculto por cada uno.
        "datos": datos.items(),
    }


def _contexto_producto(producto, tipo, form):
    """
    Contexto del modal de edición de producto.

    Se factoriza porque los tres pasos del flujo pueden devolver este mismo
    formulario: el primero para mostrarlo, y los otros dos si la validación
    falla.
    """
    return {
        "producto": producto,
        "tipo": tipo,
        "form": form,
        # Determina si el campo de stock admite decimales. Solo los productos
        # fraccionados vendidos por peso pueden tener stock fraccionario: medio
        # tornillo no existe, pero medio kilo de clavos sí.
        "stock_decimal": (
            tipo == "fraccionado" and producto.medicion == ProductoFraccionado.Medicion.PESO
        ),
    }


# ##############################################################################
# UMBRAL MÍNIMO (RF-03)
# ##############################################################################


@login_required
@bloquear_durante_recalculo
def editar_umbral(request, tipo, pk):
    """Muestra el formulario de modificación del umbral mínimo (paso 1)."""
    producto = _obtener_producto(tipo, pk)

    return render(
        request,
        PLANTILLA_UMBRAL,
        {
            "producto": producto,
            "tipo": tipo,
            "form": UmbralForm(initial={"umbral_minimo": producto.umbral_minimo}),
        },
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def confirmar_umbral(request, tipo, pk):
    """Valida el umbral y pide confirmación (paso 2)."""
    producto = _obtener_producto(tipo, pk)
    form = UmbralForm(request.POST)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_UMBRAL,
            {"producto": producto, "tipo": tipo, "form": form},
        )

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        _contexto_confirmacion(
            mensaje="¿Está seguro que desea modificar el umbral mínimo de este producto?",
            url_aplicar=reverse("inventario:aplicar_umbral", args=[tipo, pk]),
            datos={"umbral_minimo": form.cleaned_data["umbral_minimo"]},
        ),
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def aplicar_umbral(request, tipo, pk):
    """
    Guarda el nuevo umbral mínimo (paso 3).

    Se revalida el valor: llega como campo oculto del paso anterior, y nada
    impide que alguien lo altere antes de enviarlo.
    """
    producto = _obtener_producto(tipo, pk)
    form = UmbralForm(request.POST)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_UMBRAL,
            {"producto": producto, "tipo": tipo, "form": form},
        )

        # El formulario ya devuelve un entero: el umbral se expresa siempre en
    # unidades enteras, incluso para productos vendidos por peso.
    producto.umbral_minimo = form.cleaned_data["umbral_minimo"]

    # save() sin update_fields para que recalcule el estado de stock: cambiar el
    # umbral puede hacer que un producto pase de "ideal" a "bajo" sin que su
    # cantidad se haya movido.
    producto.save()

    messages.success(request, f"Se actualizó el umbral mínimo de {producto.nombre}.")
    return _redirigir_al_inventario()


# ##############################################################################
# EDICIÓN DE PRODUCTO (CU-02, CU-05)
# ##############################################################################


@login_required
@bloquear_durante_recalculo
def editar_producto(request, tipo, pk):
    """Muestra el formulario de edición con los valores actuales (paso 1)."""
    config = _obtener_tipo(tipo)
    producto = _obtener_producto(tipo, pk)

    return render(
        request,
        config["plantilla"],
        _contexto_producto(producto, tipo, config["form"](instance=producto)),
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def confirmar_producto(request, tipo, pk):
    """Valida los datos y pide confirmación (paso 2)."""
    config = _obtener_tipo(tipo)
    producto = _obtener_producto(tipo, pk)
    form = config["form"](request.POST, instance=producto)

    if not form.is_valid():
        return render(
            request,
            config["plantilla"],
            _contexto_producto(producto, tipo, form),
        )

    # Se reenvían los datos ya validados, tomados del POST original: usar
    # cleaned_data convertiría los valores a objetos de Python que después no
    # sobrevivirían al viaje por campos ocultos.
    datos = {campo: request.POST.get(campo, "") for campo in form.fields}

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        _contexto_confirmacion(
            mensaje=f"¿Está seguro que desea modificar este producto {config['etiqueta']}?",
            url_aplicar=reverse("inventario:aplicar_producto", args=[tipo, pk]),
            datos=datos,
        ),
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def aplicar_producto(request, tipo, pk):
    """
    Guarda los cambios del producto (paso 3).

    Al guardar un empaquetado, su save() recalcula el precio de venta y propaga
    al fraccionado derivado tanto ese precio como los atributos heredados. No
    hace falta hacer nada adicional acá.
    """
    config = _obtener_tipo(tipo)
    producto = _obtener_producto(tipo, pk)
    form = config["form"](request.POST, instance=producto)

    if not form.is_valid():
        return render(
            request,
            config["plantilla"],
            _contexto_producto(producto, tipo, form),
        )

    form.save()

    messages.success(request, f"Se actualizó el producto {producto.nombre}.")
    return _redirigir_al_inventario()


# ##############################################################################
# BAJA DE PRODUCTO (CU-03, CU-06)
# ##############################################################################


@login_required
@bloquear_durante_recalculo
def eliminar_producto(request, tipo, pk):
    """
    Pide confirmación para dar de baja un producto.

    No hay paso de formulario: no hay nada que completar, solo confirmar. El
    mensaje incluye el stock restante para que el usuario advierta si está por
    dar de baja algo que todavía tiene existencias.
    """

    # El fraccionado no se da de baja por separado: nace y muere con su paquete.
    # Ocultar el botón en la tabla no alcanza, porque alguien podría llegar acá
    # escribiendo la URL a mano.
    if tipo == "fraccionado":
        raise Http404("Los productos fraccionados no se dan de baja por separado.")

    config = _obtener_tipo(tipo)
    producto = _obtener_producto(tipo, pk)

    mensaje = (
        f"¿Está seguro que quiere eliminar este producto {config['etiqueta']}? "
        f"Stock restante: {producto.stock_texto}"
    )

    # Si el empaquetado tiene un fraccionado derivado, se advierte que también
    # se dará de baja: el fraccionado no puede existir sin su paquete de origen,
    # y descubrirlo después de confirmar sería una sorpresa desagradable.
    detalle = None
    if tipo == "empaquetado" and hasattr(producto, "producto_fraccionado"):
        detalle = (
            "Al eliminar este producto, se eliminará también su producto "
            f"fraccionado correspondiente: {producto.producto_fraccionado.nombre}"
        )

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        _contexto_confirmacion(
            mensaje=mensaje,
            detalle=detalle,
            url_aplicar=reverse("inventario:aplicar_eliminar", args=[tipo, pk]),
            datos={},
        ),
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def aplicar_eliminar(request, tipo, pk):
    """
    Da de baja el producto.

    Es una baja lógica: el registro conserva sus datos y solo se marca como
    inactivo. Un borrado físico rompería las ventas históricas que lo incluyeron
    y, con ellas, los informes (R-11 del análisis de riesgos).

    La transacción atómica cubre el caso del empaquetado con fraccionado: o se
    dan de baja los dos, o ninguno. Dejar el fraccionado activo con su paquete
    dado de baja produciría un producto sin origen del cual derivar su precio.
    """

    # El fraccionado no se da de baja por separado: nace y muere con su paquete.
    # Ocultar el botón en la tabla no alcanza, porque alguien podría llegar acá
    # escribiendo la URL a mano.
    if tipo == "fraccionado":
        raise Http404("Los productos fraccionados no se dan de baja por separado.")

    producto = _obtener_producto(tipo, pk)
    nombre = producto.nombre

    with transaction.atomic():
        producto.activo = False
        producto.save(update_fields=["activo"])

        if tipo == "empaquetado" and hasattr(producto, "producto_fraccionado"):
            fraccionado = producto.producto_fraccionado
            fraccionado.activo = False
            # Se llama al save del modelo base para no reejecutar la
            # sincronización con el paquete, que acá no aporta nada.
            super(ProductoFraccionado, fraccionado).save(update_fields=["activo"])

    messages.success(request, f"Se dio de baja el producto {nombre}.")
    return _redirigir_al_inventario()


@login_required
@bloquear_durante_recalculo
def agregar_producto(request):
    """
    Muestra el formulario de alta vacío (paso 1).

    Ya no hay selección previa de tipo: el alta es siempre de un producto
    empaquetado. Si se lo marca como fraccionable, el sistema crea también su
    producto fraccionado derivado, sin que el usuario tenga que darlo de alta
    por separado.
    """
    return render(request, PLANTILLA_ALTA, {"form": ProductoEmpaquetadoAltaForm()})


@login_required
@bloquear_durante_recalculo
@require_POST
def confirmar_agregar(request):
    """
    Valida los datos y pide confirmación (paso 2).

    Si la validación falla se vuelve a mostrar el formulario con los errores,
    para que el usuario corrija sin perder lo que había cargado.
    """
    form = ProductoEmpaquetadoAltaForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA, {"form": form})

    # Se reenvían los datos tal como llegaron y no los ya convertidos: los
    # objetos de Python que produce cleaned_data no sobrevivirían al viaje por
    # campos ocultos.
    datos = {campo: request.POST.get(campo, "") for campo in form.fields}

    # La casilla de fraccionable no aparece en el POST cuando está sin marcar,
    # así que el diccionario por comprensión la guardaría como cadena vacía. El
    # formulario interpretaría esa cadena como "sin marcar", que es lo correcto,
    # pero conviene ser explícito para que no dependa de esa coincidencia.
    if not form.cleaned_data["es_fraccionable"]:
        datos.pop("es_fraccionable", None)

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        _contexto_confirmacion(
            mensaje="¿Está seguro de que desea agregar este producto?",
            url_aplicar=reverse("inventario:aplicar_agregar"),
            datos=datos,
        )
        | {"url_volver": reverse("inventario:volver_agregar")},
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def volver_agregar(request):
    """
    Regresa al formulario conservando lo que el usuario había cargado.

    Es lo que hace el botón Cancelar de la confirmación. Volver directo al
    inventario obligaría a recargar los doce campos por corregir uno solo, que
    es justamente lo que el usuario suele querer hacer al llegar a la
    confirmación y notar un dato mal cargado.
    """
    return render(
        request,
        PLANTILLA_ALTA,
        {"form": ProductoEmpaquetadoAltaForm(request.POST)},
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def aplicar_agregar(request):
    """
    Da de alta el producto y, si corresponde, su fraccionado derivado (paso 3).

    Se revalidan los datos: llegan como campos ocultos del paso anterior, y
    nada impide que alguien los altere antes de enviarlos. Esa revalidación es
    además la que detecta si otro usuario ocupó el código mientras tanto.

    El save() del formulario crea ambos productos dentro de una transacción
    atómica, de modo que no pueda quedar un paquete marcado como fraccionable
    sin su fraccionado correspondiente.
    """
    form = ProductoEmpaquetadoAltaForm(request.POST)

    if not form.is_valid():
        return render(request, PLANTILLA_ALTA, {"form": form})

    paquete, fraccionado = form.save()

    if fraccionado is not None:
        mensaje = f"Se agregaron los productos {paquete.nombre} " f"y {fraccionado.nombre}."
    else:
        mensaje = f"Se agregó el producto {paquete.nombre}."

    messages.success(request, mensaje)
    return _redirigir_al_inventario()


def _obtener_fraccionado(pk):
    """
    Recupera un producto fraccionado activo por su clave primaria.

    Se filtra por activo=True para que uno dado de baja no pueda recibir stock
    escribiendo la URL a mano: sigue existiendo en la base por el historial de
    ventas, pero no debe volver a la operación.
    """
    return get_object_or_404(ProductoFraccionado, pk=pk, activo=True)


def _contexto_fraccionar(fraccionado, form):
    """
    Contexto del modal de fraccionamiento.

    Se factoriza porque los tres pasos del flujo pueden devolver este mismo
    formulario: el primero para mostrarlo, y los otros dos si la validación
    falla.
    """
    return {
        "fraccionado": fraccionado,
        "paquete": fraccionado.paquete_origen,
        "form": form,
    }


@login_required
@bloquear_durante_recalculo
def fraccionar_producto(request, pk):
    """Muestra el formulario de fraccionamiento (paso 1)."""
    fraccionado = _obtener_fraccionado(pk)

    return render(
        request,
        PLANTILLA_FRACCIONAR,
        _contexto_fraccionar(
            fraccionado,
            FraccionarForm(paquete=fraccionado.paquete_origen, initial={"cantidad": 1}),
        ),
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def confirmar_fraccionar(request, pk):
    """
    Valida la cantidad y pide confirmación (paso 2).

    El mensaje incluye el stock que quedará en el paquete de origen: es el dato
    que permite advertir si la operación deja el almacén desabastecido antes de
    ejecutarla, no después.
    """
    fraccionado = _obtener_fraccionado(pk)
    paquete = fraccionado.paquete_origen
    form = FraccionarForm(request.POST, paquete=paquete)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_FRACCIONAR,
            _contexto_fraccionar(fraccionado, form),
        )

    cantidad = form.cleaned_data["cantidad"]
    plural = "es" if cantidad != 1 else ""
    restantes = form.stock_restante
    plural_restantes = "es" if restantes != 1 else ""

    mensaje = (
        f"¿Está seguro que desea fraccionar {cantidad} unidad{plural} "
        f"del producto {paquete.nombre}?"
    )
    detalle = (
        f"Esta acción dejará al producto de origen con {restantes} "
        f"unidad{plural_restantes} restante{plural_restantes}, y sumará "
        f"{formatear_decimal(form.unidades_resultantes)} al stock de "
        f"{fraccionado.nombre}."
    )

    return render(
        request,
        PLANTILLA_CONFIRMAR,
        _contexto_confirmacion(
            mensaje=mensaje,
            detalle=detalle,
            url_aplicar=reverse("inventario:aplicar_fraccionar", args=[pk]),
            datos={"cantidad": cantidad},
        )
        | {"url_volver": reverse("inventario:volver_fraccionar", args=[pk])},
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def volver_fraccionar(request, pk):
    """
    Regresa al formulario conservando la cantidad ingresada.

    Es lo que hace el botón Cancelar de la confirmación. Volver al inventario
    obligaría a reabrir el modal y volver a escribir la cantidad por corregir un
    número que el usuario ya tenía casi bien.
    """
    fraccionado = _obtener_fraccionado(pk)

    return render(
        request,
        PLANTILLA_FRACCIONAR,
        _contexto_fraccionar(
            fraccionado,
            FraccionarForm(request.POST, paquete=fraccionado.paquete_origen),
        ),
    )


@login_required
@bloquear_durante_recalculo
@require_POST
def aplicar_fraccionar(request, pk):
    """
    Ejecuta el fraccionamiento (paso 3).

    Mueve stock de un producto al otro: descuenta paquetes cerrados del
    empaquetado y suma las unidades sueltas equivalentes al fraccionado.

    Se revalida la cantidad porque llega como campo oculto del paso anterior, y
    porque entre la confirmación y el envío otro usuario pudo haber vendido
    parte del stock: la comprobación contra el disponible se hace contra el
    valor actual, no contra el que se mostró en pantalla.

    La transacción atómica es lo que impide que las unidades se dupliquen o se
    pierdan: o se descuentan del paquete y se suman al fraccionado, o no ocurre
    ninguna de las dos cosas. Sin ella, una falla entre ambos guardados dejaría
    stock creado de la nada o desaparecido sin explicación.
    """
    fraccionado = _obtener_fraccionado(pk)
    paquete = fraccionado.paquete_origen
    form = FraccionarForm(request.POST, paquete=paquete)

    if not form.is_valid():
        return render(
            request,
            PLANTILLA_FRACCIONAR,
            _contexto_fraccionar(fraccionado, form),
        )

    cantidad = form.cleaned_data["cantidad"]
    unidades = form.unidades_resultantes

    with transaction.atomic():
        paquete.cantidad_stock -= cantidad
        # save() completo y no update_fields: recalcula el estado de stock, que
        # puede haber pasado a "bajo" o "sin stock" tras el descuento.
        paquete.save()

        fraccionado.cantidad_stock += unidades
        fraccionado.save()

    messages.success(
        request,
        f"Se fraccionaron {cantidad} unidades de {paquete.nombre}. "
        f"{fraccionado.nombre} sumó {formatear_decimal(unidades)} al stock.",
    )
    return _redirigir_al_inventario()
