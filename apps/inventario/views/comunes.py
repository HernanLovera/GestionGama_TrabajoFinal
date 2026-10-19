from ..forms import ProductoEmpaquetadoForm, ProductoFraccionadoForm
from ..models import Producto

TIPOS = {
    Producto.TipoProducto.EMPAQUETADO: {
        "form": ProductoEmpaquetadoForm,
        "etiqueta": "empaquetado",
        "plantilla": "inventario/partials/_modal_producto_empaquetado.html",
    },
    Producto.TipoProducto.FRACCIONADO: {
        "form": ProductoFraccionadoForm,
        "etiqueta": "fraccionado",
        "plantilla": "inventario/partials/_modal_producto_fraccionado.html",
    },
}


def obtener_producto(pk):
    """
    Busca un producto activo por su clave primaria y devuelve su instancia
    concreta (empaquetado o fraccionado), o None si no existe o está dado de
    baja. Así, aunque alguien escriba a mano la dirección de un producto dado
    de baja, no va a poder modificarlo.
    """
    producto = Producto.objects.filter(pk=pk, baja=False).first()
    return producto.obtener_inst_hija if producto else None


def config_segun_tipo(producto):
    """
    Busca en TIPOS la configuración (formulario y plantilla) que le
    corresponde a un producto, según sea empaquetado o fraccionado.
    """
    return TIPOS[producto.tipo_producto]


def contexto_producto(producto, form):
    """
    Arma el contexto que necesita el modal de edición de un producto.

    Incluye si el campo de stock debe admitir decimales, algo que solo
    pasa en los fraccionados que se venden por peso: medio tornillo no
    existe, pero medio kilo de clavos sí.
    """
    return {
        "producto": producto,
        "tipo": producto.tipo_producto,
        "form": form,
        # Determina si el campo de stock admite decimales. Solo los productos
        # fraccionados vendidos por peso pueden tener stock fraccionario: medio
        # tornillo no existe, pero medio kilo de clavos sí.
        "stock_decimal": (
            producto.es_fraccionado and producto.tipo_medicion == Producto.TipoMedicion.PESO
        ),
    }
