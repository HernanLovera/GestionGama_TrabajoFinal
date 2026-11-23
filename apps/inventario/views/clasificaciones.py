from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from apps.auditoria.servicios import instancia
from apps.comun.operaciones import ejecutar_operacion
from apps.usuarios.servicios import tiene_permiso

from ..forms import CategoriaForm, MarcaForm, ModeloForm, TamanoForm
from ..models import (
    Categoria,
    Marca,
    Modelo,
    Tamano,
)

# Las cuatro clasificaciones se gestionan con las mismas vistas. Lo que cambia
# entre ellas (modelo, formulario y cómo nombrarlas en los mensajes) se toma de
# acá según el tipo que llega en la URL.
CLASIFICACIONES = {
    "categoria": {
        "modelo": Categoria,
        "form": CategoriaForm,
        "titulo": "Categorías",
        "singular": "categoría",
        "articulo": "la",
        "genero": "a",
    },
    "marca": {
        "modelo": Marca,
        "form": MarcaForm,
        "titulo": "Marcas",
        "singular": "marca",
        "articulo": "la",
        "genero": "a",
    },
    "modelo": {
        "modelo": Modelo,
        "form": ModeloForm,
        "titulo": "Modelos",
        "singular": "modelo",
        "articulo": "el",
        "genero": "o",
    },
    "tamano": {
        "modelo": Tamano,
        "form": TamanoForm,
        "titulo": "Tamaños",
        "singular": "tamaño",
        "articulo": "el",
        "genero": "o",
    },
}

PLANTILLA_CLASIFICACIONES = "inventario/partials/_modal_clasificaciones.html"
PLANTILLA_LISTA_CLASIFICACIONES = "inventario/partials/_lista_clasificaciones.html"
PLANTILLA_CONFIRMAR = "inventario/partials/_modal_confirmar.html"

# Todos los mensajes (éxito, falta de permiso, inexistente, falla) se devuelven
# como una página normal dentro del modal y no como una respuesta de error
# (403, 404, 500): HTMX no muestra el contenido de las respuestas de error, así
# que el usuario no vería nada.


def armar_contexto(tipo):
    """
    Junta los datos que necesita cualquier vista de clasificaciones: cuál
    es el tipo, cómo se llama, qué artículo y género usar en los textos, el
    listado de ítems y un formulario de alta vacío.

    Solo se listan las clasificaciones activas: una dada de baja deja de
    ofrecerse, aunque su registro se conserve.

    Si el tipo no es una de las cuatro clasificaciones válidas, devuelve
    un 404.
    """
    if tipo not in CLASIFICACIONES:
        raise Http404("Tipo de clasificación no válido.")

    clasificacion = CLASIFICACIONES[tipo]
    items = clasificacion["modelo"].objects.filter(baja=False)

    contexto = {
        "clasificacion": tipo,
        "titulo": clasificacion["titulo"],
        "singular": clasificacion["singular"],
        "articulo": clasificacion["articulo"],
        "genero": clasificacion["genero"],
        "items": items,
        "form": clasificacion["form"](),
    }

    return contexto


@login_required
def gestionar_clasificaciones(request, tipo):
    """
    Muestra el modal con el listado de una clasificación (categorías,
    marcas, modelos o tamaños) y el formulario para agregar una nueva.

    Ver la lista solo requiere haber iniciado sesión: los permisos se
    controlan recién cuando el usuario intenta dar de alta o de baja.
    """

    contexto = armar_contexto(tipo)

    return render(request, PLANTILLA_CLASIFICACIONES, contexto)


@login_required
@require_POST
def crear_clasificacion(request, tipo):
    """
    Da de alta una clasificación a partir del formulario.

    El formulario solo recibe los datos; las reglas del nombre (vacío,
    largo, repetido) y de la jerarquía de categorías las valida el modelo
    al guardar. Siempre se devuelve la lista (el fragmento del modal):

    - sin permiso de alta, con el aviso de que no tiene acceso;
    - con datos inválidos, con el error junto al formulario;
    - si el alta falla por un motivo inesperado, con un aviso de que no se
      pudo realizar;
    - si se registra, actualizada y con el mensaje de éxito.
    """

    contexto = armar_contexto(tipo)
    clasificacion = CLASIFICACIONES[tipo]

    if not tiene_permiso(request.user, f"inventario.alta_{tipo}"):
        contexto["mensaje_error"] = (
            f"No tiene acceso para dar de alta {clasificacion['articulo']} "
            f"{clasificacion['singular']}."
        )
        return render(request, PLANTILLA_LISTA_CLASIFICACIONES, contexto)

    form = clasificacion["form"](request.POST)

    if form.is_valid():
        nombre = form.cleaned_data["nombre"]
        try:
            # cleaned_data trae el nombre y, en las categorías, también la
            # categoría padre (o None si es una categoría raíz): para una
            # categoría queda create(nombre=…, padre=…) y para el resto,
            # create(nombre=…).
            #
            # ejecutar_operacion guarda y además anuncia si el alta se hizo o
            # no, para que el módulo de notificaciones avise al usuario.
            ejecutar_operacion(
                request.user,
                f"Alta de {clasificacion['singular']}",
                nombre,
                clasificacion["modelo"].objects.create,
                **form.cleaned_data,
                despues=lambda creada: {clasificacion["singular"]: instancia(creada)},
            )
        except ValidationError as error:
            # El modelo rechazó los datos (por ejemplo, un nombre repetido):
            # el error se muestra en el campo que corresponde.
            form.add_error(None, error)
        except Exception:
            # Falla inesperada (por ejemplo, la base de datos no responde). La
            # operación ya quedó registrada en el log y anunciada como fallida.
            contexto["mensaje_error"] = (
                f"No se pudo dar de alta {clasificacion['articulo']} "
                f"{clasificacion['singular']}. Intente nuevamente."
            )
        else:
            # No hace falta volver a armar el contexto: la lista se consulta
            # recién al dibujar la página, así que ya incluye la nueva, y el
            # formulario del contexto sigue siendo el vacío del principio.
            contexto["mensaje_exito"] = (
                f"{clasificacion['singular'].capitalize()} \"{nombre}\" "
                f"registrad{clasificacion['genero']} con éxito."
            )
            respuesta = render(request, PLANTILLA_LISTA_CLASIFICACIONES, contexto)
            # Avisa a la pantalla del inventario que las clasificaciones cambiaron,
            # para que actualice sus filtros sin recargar.
            respuesta["HX-Trigger"] = "clasificacionesActualizadas"
            return respuesta

    contexto["form"] = form
    return render(request, PLANTILLA_LISTA_CLASIFICACIONES, contexto)


@login_required
@require_GET
def solicitar_baja_clasificacion(request, tipo, pk):
    """
    Primer paso de la baja: se ejecuta al hacer clic en el tacho de basura.

    No modifica nada. Verifica si la clasificación se puede dar de baja y,
    según el caso, muestra:

    - la ventana "¿Está seguro…?", si ningún producto activo la usa y (si es
      una categoría) no tiene subcategorías activas;
    - lo que impide la baja (los productos o las subcategorías), si los hay;
    - un aviso de que no existe, si no existe o ya fue dada de baja (por
      ejemplo, si otro usuario la dio de baja mientras tanto);
    - un aviso de que no tiene acceso, si el usuario no tiene el permiso.
    """

    contexto = armar_contexto(tipo)
    clasificacion = CLASIFICACIONES[tipo]

    if not tiene_permiso(request.user, f"inventario.baja_{tipo}"):
        contexto["mensaje_error"] = (
            f"No tiene acceso para dar de baja {clasificacion['articulo']} "
            f"{clasificacion['singular']}."
        )
        return render(request, PLANTILLA_CLASIFICACIONES, contexto)

    # Una dada de baja se trata igual que una inexistente: ya no se ofrece.
    item = clasificacion["modelo"].objects.filter(pk=pk, baja=False).first()

    if item is None:
        contexto["mensaje_error"] = (
            f"{clasificacion['articulo'].capitalize()} {clasificacion['singular']} no existe."
        )
        return render(request, PLANTILLA_CLASIFICACIONES, contexto)

    # Solo las categorías tienen subcategorías.
    productos = item.productos_asignados()
    subcategorias = item.subcategorias_activas() if tipo == "categoria" else []

    if productos.exists() or subcategorias:
        # "bloqueo" hace que el modal muestre lo que impide la baja en lugar
        # de la lista.
        contexto.update(
            bloqueo=True,
            nombre_item=item.nombre,
            productos=productos,
            subcategorias=subcategorias,
        )
        return render(request, PLANTILLA_CLASIFICACIONES, contexto)

    # Ventana de confirmación. "Aceptar" envía la baja a la vista de
    # confirmación (con el id de la clasificación en la URL); "Cancelar"
    # vuelve a la lista.
    return render(
        request,
        PLANTILLA_CONFIRMAR,
        {
            "mensaje": (
                f"¿Está seguro de que desea dar de baja {clasificacion['articulo']} "
                f"{clasificacion['singular']} {item.nombre}?"
            ),
            "url_aplicar": reverse("inventario:confirmar_baja_clasificacion", args=[tipo, pk]),
            "url_volver": reverse("inventario:gestionar_clasificaciones", args=[tipo]),
        },
    )


@login_required
@require_POST
def confirmar_baja_clasificacion(request, tipo, pk):
    """
    Segundo paso de la baja: se ejecuta al aceptar la ventana "¿Está
    seguro…?".

    Da de baja la clasificación de forma lógica (el registro se conserva,
    marcado como dado de baja). La operación del modelo vuelve a verificar
    que nada la use, porque entre la solicitud y la confirmación otro
    usuario pudo haberla asignado a un producto; en ese caso se muestra lo
    que impide la baja. Si se realiza, se devuelve el modal con la lista
    actualizada y el mensaje de éxito.
    """

    contexto = armar_contexto(tipo)
    clasificacion = CLASIFICACIONES[tipo]

    if not tiene_permiso(request.user, f"inventario.baja_{tipo}"):
        contexto["mensaje_error"] = (
            f"No tiene acceso para dar de baja {clasificacion['articulo']} "
            f"{clasificacion['singular']}."
        )
        return render(request, PLANTILLA_CLASIFICACIONES, contexto)

    item = clasificacion["modelo"].objects.filter(pk=pk, baja=False).first()

    if item is None:
        contexto["mensaje_error"] = (
            f"{clasificacion['articulo'].capitalize()} {clasificacion['singular']} no existe."
        )
        return render(request, PLANTILLA_CLASIFICACIONES, contexto)

    try:
        # Igual que en el alta: da de baja y anuncia el resultado.
        ejecutar_operacion(
            request.user,
            f"Baja de {clasificacion['singular']}",
            item.nombre,
            item.dar_baja,
            antes=lambda: {clasificacion["singular"]: instancia(item)},
            despues=lambda _: {
                clasificacion["singular"]: instancia(type(item).objects.get(pk=item.pk))
            },
        )
    except ValidationError:
        # dar_baja() la rechazó porque algo la usa: se muestra qué.
        contexto.update(
            bloqueo=True,
            nombre_item=item.nombre,
            productos=item.productos_asignados(),
            subcategorias=item.subcategorias_activas() if tipo == "categoria" else [],
        )
        return render(request, PLANTILLA_CLASIFICACIONES, contexto)
    except Exception:
        # Falla inesperada: la clasificación sigue activa y la lista, igual.
        contexto["mensaje_error"] = (
            f"No se pudo dar de baja {clasificacion['articulo']} "
            f"{clasificacion['singular']}. Intente nuevamente."
        )
        return render(request, PLANTILLA_CLASIFICACIONES, contexto)

    # La lista se consulta recién al dibujar la página, así que ya no incluye
    # la que se acaba de dar de baja.
    contexto["mensaje_exito"] = (
        f"{clasificacion['singular'].capitalize()} \"{item.nombre}\" "
        f"dad{clasificacion['genero']} de baja con éxito."
    )
    respuesta = render(request, PLANTILLA_CLASIFICACIONES, contexto)
    # Avisa a la pantalla del inventario que las clasificaciones cambiaron, para
    # que actualice sus filtros sin recargar.
    respuesta["HX-Trigger"] = "clasificacionesActualizadas"
    return respuesta
