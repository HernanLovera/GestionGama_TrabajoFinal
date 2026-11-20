"""
Formularios del módulo de Pedidos — Gestión Gama.
"""

from decimal import Decimal, InvalidOperation

from django import forms

from apps.inventario.models import ProductoEmpaquetado
from apps.proveedores.forms import ConsultaForm
from apps.proveedores.models import Consulta, ItemCatalogoPrecios, Proveedor

from .models import Pedido

PROVEEDOR_INEXISTENTE = "El proveedor no existe."


class FiltroPedidosForm(forms.Form):
    """
    La búsqueda y los filtros de la lista de pedidos: el texto buscado en el
    código, el estado y un día (el del campo de fecha, en formato aaaa-mm-dd).
    Llegan en la dirección y pueden escribirse a mano, así que ningún valor da
    error: el texto se toma sin los espacios de los extremos, y un valor que no
    se puede validar no restringe.
    """

    q = forms.CharField(required=False)
    estado = forms.ChoiceField(choices=Pedido.Estado.choices, required=False)
    fecha = forms.DateField(required=False, input_formats=["%Y-%m-%d"])

    def filtros(self):
        """Los filtros validados; lo que no se pudo validar, vacío."""
        self.is_valid()
        return {"q": "", "estado": "", "fecha": None, **self.cleaned_data}


# ############################################################################
# CREAR UN PEDIDO
# ############################################################################


class ProveedorPedidoForm(forms.Form):
    """
    El proveedor del pedido: uno activo, con al menos una fila del catálogo que
    se puede pedir. Los que se ofrecen quedan ordenados por nombre.
    """

    proveedor = forms.ModelChoiceField(
        queryset=Proveedor.objects.filter(
            baja=False,
            pk__in=ItemCatalogoPrecios.datos_para_pedido().values("catalogo__proveedor"),
        ).order_by("nombre_proveedor", "pk"),
        error_messages={
            "required": "Debe seleccionar un proveedor.",
            "invalid_choice": PROVEEDOR_INEXISTENTE,
        },
    )


class ProductosPedidoForm(ProveedorPedidoForm):
    """
    Los datos del pedido: el proveedor y la tabla de productos, con las filas
    del catálogo, sus cantidades y, desde la confirmación, el precio que se
    mostró de cada una (tres listas en el mismo orden, una fila por producto).

    Cada cantidad se controla por separado y guarda su error, para mostrarlo en
    su fila. Una fila que ya no se puede pedir, que no es del catálogo del
    proveedor o cuyo precio no es el que se mostró se informa arriba (el
    catálogo cambió); las que se pueden pedir quedan, con su precio actual. Una
    fila repetida se cuenta una vez.
    """

    filas = forms.Field(required=False)
    cantidades = forms.Field(required=False)
    precios = forms.Field(required=False)

    # Al agregar un producto, las cantidades todavía no se controlan.
    controlar_cantidades = True
    # Sin productos no hay pedido; desde una consulta, sus productos ya están.
    exigir_un_producto = True

    def clean(self):
        datos = super().clean()
        self.filas = []
        proveedor = datos.get("proveedor")
        if proveedor is None:
            return datos

        claves = self.data.getlist("filas")
        cantidades = self.data.getlist("cantidades")
        precios = self.data.getlist("precios")
        pedibles = (
            ItemCatalogoPrecios.datos_para_pedido()
            .filter(catalogo__proveedor=proveedor)
            .in_bulk([int(clave) for clave in claves if clave.isdigit()])
        )
        productos = {
            producto.cod_producto: producto
            for producto in ProductoEmpaquetado.objects.filter(
                baja=False, cod_producto__in=[fila.cod_producto for fila in pedibles.values()]
            )
        }
        cambio = False
        for posicion, clave in enumerate(claves):
            fila = pedibles.get(int(clave)) if clave.isdigit() else None
            if fila is None:
                cambio = True
                continue
            if any(elegida["fila"] == fila for elegida in self.filas):
                continue
            try:
                mostrado = Decimal(precios[posicion])
            except (IndexError, InvalidOperation):
                mostrado = None
            if precios and mostrado != fila.precio_compra:
                cambio = True
            texto = cantidades[posicion].strip() if posicion < len(cantidades) else ""
            error = ConsultaForm.error_de_cantidad(texto) if self.controlar_cantidades else None
            self.filas.append(
                {
                    "fila": fila,
                    "producto": productos[fila.cod_producto],
                    "cantidad": texto,
                    "mostrado": mostrado,
                    "error": error,
                }
            )

        if cambio:
            self.add_error(None, "El catálogo del proveedor cambió: revise el pedido.")
        elif not self.filas and self.controlar_cantidades and self.exigir_un_producto:
            self.add_error(None, "Debe ingresar la cantidad de al menos un producto.")
        if any(fila["error"] for fila in self.filas):
            # El detalle va en cada fila; esto solo marca el formulario como inválido.
            self.add_error("cantidades", "Hay cantidades que corregir.")
        return datos

    def productos_elegidos(self):
        """Las filas con su cantidad y el precio mostrado, como las recibe el pedido."""
        return [(fila["fila"], int(fila["cantidad"]), fila["mostrado"]) for fila in self.filas]

    def datos_validados(self):
        """Lo que viaja oculto: a la confirmación, a la pregunta de cancelar y de vuelta."""
        return {
            "proveedor": [self.cleaned_data["proveedor"].pk],
            "filas": [fila["fila"].pk for fila in self.filas],
            "cantidades": [fila["cantidad"] for fila in self.filas],
            # Como texto: en la plantilla, un número se mostraría con coma decimal.
            "precios": [str(fila["fila"].precio_compra) for fila in self.filas],
        }


class AgregarProductoPedidoForm(ProductosPedidoForm):
    """
    Agrega a la tabla la fila elegida en las sugerencias, con la cantidad en 1.
    Recibe también lo que ya tenía la ventana: las cantidades escritas se
    conservan sin controlarlas. Si la fila elegida no es del catálogo del
    proveedor o no se puede pedir, o ya está en la tabla, lo informa y no la
    agrega.
    """

    fila = forms.CharField(required=False)
    controlar_cantidades = False

    def clean(self):
        datos = super().clean()
        if datos.get("proveedor") is None:
            return datos
        clave = datos.get("fila", "")
        fila = (
            ItemCatalogoPrecios.datos_para_pedido()
            .filter(catalogo__proveedor=datos["proveedor"], pk=int(clave))
            .first()
            if clave.isdigit()
            else None
        )
        if fila is None:
            self.add_error(None, "El producto no existe.")
        elif any(elegida["fila"] == fila for elegida in self.filas):
            self.add_error(None, "El producto ya está en la lista.")
        else:
            producto = ProductoEmpaquetado.objects.get(cod_producto=fila.cod_producto)
            self.filas.append(
                {
                    "fila": fila,
                    "producto": producto,
                    "cantidad": "1",
                    "mostrado": None,
                    "error": None,
                }
            )
        return datos


class BusquedaProductoPedidoForm(ProveedorPedidoForm):
    """
    El texto del buscador de productos del pedido, sin los espacios de los
    extremos, y el proveedor en cuyo catálogo se busca. Un texto que no se
    puede validar es como el buscador vacío.
    """

    busqueda = forms.CharField(required=False)


# ############################################################################
# REALIZAR UN PEDIDO DESDE UNA CONSULTA
# ############################################################################


class ProductosPedidoConsultaForm(ProductosPedidoForm):
    """
    Los datos del pedido desde una consulta: la respuesta del proveedor elegido
    (llega en la dirección, no de la pantalla), los productos que ofreció en
    ella, fijos, y las filas de su catálogo que se agregaron, con sus
    cantidades y los precios mostrados, como en ProductosPedidoForm.

    La consulta tiene que seguir respondida y el proveedor tiene que haber
    ofrecido al menos un producto; si no, el error va en el proveedor (la
    ventana no se puede mostrar). Una fila agregada cuyo producto vino de la
    consulta se informa y se quita. Sin filas agregadas, el pedido lleva solo
    los productos de la consulta.
    """

    # Cualquier proveedor activo: el que respondió puede no tener catálogo.
    proveedor = forms.ModelChoiceField(
        queryset=Proveedor.objects.filter(baja=False),
        error_messages={"invalid_choice": PROVEEDOR_INEXISTENTE},
    )
    exigir_un_producto = False

    def __init__(self, data, respuesta):
        # El proveedor es el de la respuesta, no el que diga la pantalla.
        datos = data.copy()
        datos["proveedor"] = respuesta.proveedor_id
        super().__init__(datos)
        self.respuesta = respuesta
        self.de_la_consulta = []

    def clean(self):
        datos = super().clean()
        if self.respuesta.consulta.estado != Consulta.Estado.RESPONDIDA:
            self.add_error(
                "proveedor",
                "Ya no se puede realizar un pedido de esta consulta: su estado ya no es "
                "respondida.",
            )
            return datos
        self.de_la_consulta = list(
            self.respuesta.items.filter(hay_disponible=True)
            .select_related("producto__marca", "producto__modelo", "producto__tamano")
            .order_by("pk")
        )
        if not self.de_la_consulta:
            self.add_error(
                "proveedor", "Ese proveedor no tiene productos disponibles en esta consulta."
            )
            return datos
        codigos = {item.producto.cod_producto for item in self.de_la_consulta}
        repetidas = [fila for fila in self.filas if fila["producto"].cod_producto in codigos]
        if repetidas:
            self.filas = [fila for fila in self.filas if fila not in repetidas]
            self.add_error(None, "El producto ya está en la lista.")
        return datos


class AgregarProductoPedidoConsultaForm(ProductosPedidoConsultaForm, AgregarProductoPedidoForm):
    """
    Agrega a la tabla de la ventana de la consulta la fila elegida en las
    sugerencias, como AgregarProductoPedidoForm. Además, si su producto vino de
    la consulta, informa que ya está en la lista y no la agrega.
    """


# ############################################################################
# RECHAZAR UN PEDIDO
# ############################################################################


class RechazoPedidoForm(forms.Form):
    """
    La razón del rechazo, obligatoria y una de las cuatro, y la aclaración
    opcional, de hasta 200 caracteres, sin los espacios de los extremos.
    """

    razon = forms.ChoiceField(
        choices=Pedido.Razon.choices,
        error_messages={
            "required": "Seleccione la razón del rechazo.",
            "invalid_choice": "Seleccione la razón del rechazo.",
        },
    )
    aclaracion = forms.CharField(
        required=False,
        max_length=200,
        error_messages={"max_length": "La aclaración no puede superar los 200 caracteres."},
    )
