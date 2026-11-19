import os
import re
from decimal import Decimal, InvalidOperation

from django import forms
from django.conf import settings
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.validators import MaxLengthValidator

from apps.inventario.models import ProductoEmpaquetado

from .catalogo import leer_catalogo, muestra_del_catalogo
from .models import Consulta, ItemCatalogoPrecios, Proveedor, error_del_precio

# La firma de la referencia al archivo temporal de un catálogo: identifica para
# qué es la firma, y vence a las 5 horas.
SAL_DEL_TEMPORAL = "proveedores.catalogo_temporal"
NO_DISPONIBLE = "El archivo del catálogo ya no está disponible: vuelva a elegirlo."


def ruta_del_temporal(nombre):
    """
    La ruta del archivo temporal con ese nombre, dentro de la carpeta de los
    temporales. Solo acepta los nombres que pone el sistema (32 letras y números
    al azar y la extensión), así nunca apunta afuera de la carpeta.
    """
    if not re.fullmatch(r"[0-9a-f]{32}\.(xlsx|csv)", nombre or ""):
        raise ValidationError(NO_DISPONIBLE)
    return os.path.join(settings.MEDIA_ROOT, "temporales", nombre)


def abrir_temporal(referencia):
    """
    Abre el archivo temporal de la referencia firmada: controla la firma y que
    no haya vencido (5 horas) y que el archivo siga estando. Devuelve lo que
    lleva la referencia (el nombre del temporal, el original y, si ya se
    eligieron, las columnas), la ruta y el archivo, con su nombre original.
    """
    try:
        datos = signing.loads(referencia, salt=SAL_DEL_TEMPORAL, max_age=5 * 60 * 60)
        ruta = ruta_del_temporal(datos.get("temporal"))
        with open(ruta, "rb") as guardado:
            archivo = ContentFile(guardado.read(), name=datos["original"])
    except (signing.BadSignature, OSError, KeyError, TypeError, AttributeError) as error:
        raise ValidationError(NO_DISPONIBLE) from error
    return datos, ruta, archivo


class FiltroProveedoresForm(forms.Form):
    """
    La búsqueda de la lista de proveedores: el texto buscado en el nombre.
    Llega en la dirección y puede escribirse a mano, así que ningún valor da
    error: la búsqueda se toma sin los espacios de los extremos, y una que no
    se puede validar queda sin texto.
    """

    q = forms.CharField(required=False)

    def filtros(self):
        """La búsqueda validada; si no se pudo validar, sin texto."""
        self.is_valid()
        return {"q": "", **self.cleaned_data}


class ProveedorAltaForm(forms.ModelForm):
    """
    Formulario del alta de un proveedor. Las reglas de cada dato y sus
    mensajes son los del modelo (el formulario no agrega los suyos), y cada
    dato se toma sin los espacios de los extremos. Los datos llevan los nombres
    del modelo relacional, como en los contratos. La dirección y el teléfono
    son opcionales.
    """

    class Meta:
        model = Proveedor
        fields = [
            "nombre_proveedor",
            "correo_proveedor",
            "direccion_proveedor",
            "telefono_proveedor",
        ]
        labels = {
            "nombre_proveedor": "Nombre",
            "correo_proveedor": "Correo electrónico",
            "direccion_proveedor": "Dirección (opcional)",
            "telefono_proveedor": "Teléfono (opcional)",
        }

    # El catálogo de precios, opcional. El archivo se elige en el formulario; la
    # confirmación lleva oculta la referencia firmada al archivo temporal donde
    # quedó guardado hasta aceptar.
    archivo_excel = forms.FileField(
        required=False, allow_empty_file=True, label="Catálogo del proveedor (opcional)"
    )
    catalogo_temporal = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Los datos obligatorios y los largos máximos se informan con los
        # mensajes del modelo. Donde el modelo no tiene un mensaje para el
        # largo (el teléfono, limitado por su formato), el largo lo controla
        # el modelo. El catálogo no es un dato del proveedor: se controla aparte.
        for nombre in self._meta.fields:
            campo = self.fields[nombre]
            mensajes = Proveedor._meta.get_field(nombre).error_messages
            if campo.required:
                campo.error_messages["required"] = mensajes["blank"]
            if "max_length" in mensajes:
                campo.error_messages["max_length"] = mensajes["max_length"]
            else:
                campo.max_length = None
                campo.validators = [
                    validador
                    for validador in campo.validators
                    if not isinstance(validador, MaxLengthValidator)
                ]

    def clean_archivo_excel(self):
        """
        Lee el catálogo elegido: si se puede usar, quedan sus productos; si no,
        el error con los problemas, y el rechazo, para avisarle al gerente. Si
        lo único que falta es reconocer alguna columna por su título, no es un
        rechazo: queda la muestra del archivo, para que el usuario elija las
        columnas. Se acepta un solo archivo.
        """
        archivo = self.cleaned_data.get("archivo_excel")
        self.filas_catalogo = None
        self.catalogo_rechazado = None
        self.muestra_catalogo = None
        if len(self.files.getlist(self.add_prefix("archivo_excel"))) > 1:
            raise ValidationError("Solo se puede subir un archivo.")
        if archivo:
            try:
                try:
                    self.filas_catalogo = leer_catalogo(archivo)
                except ValidationError as error:
                    if not any(e.code == "faltan_columnas" for e in error.error_list):
                        raise
                    self.muestra_catalogo = muestra_del_catalogo(archivo)
            except ValidationError as error:
                self.catalogo_rechazado = (os.path.basename(archivo.name), error.messages)
                raise
        return archivo

    def clean_catalogo_temporal(self):
        """
        Controla la referencia al archivo temporal que trae la confirmación: que
        la firma sea válida y no haya vencido (5 horas), que el archivo siga
        estando y que se pueda volver a leer, con las columnas elegidas si las
        lleva la referencia. Deja el archivo, con su nombre original, y sus
        productos. Si el archivo está pero no se puede leer, igual queda su ruta,
        para borrarlo al cancelar.
        """
        referencia = self.cleaned_data.get("catalogo_temporal")
        self.temporal = None
        if not referencia:
            return ""
        datos, ruta, archivo = abrir_temporal(referencia)
        self.temporal = {
            "ruta": ruta,
            "archivo": archivo,
            "filas": None,
            "columnas": datos.get("columnas"),
        }
        try:
            self.temporal["filas"] = leer_catalogo(archivo, columnas=datos.get("columnas"))
        except ValidationError as error:
            raise ValidationError(NO_DISPONIBLE) from error
        return referencia

    def agregar_errores(self, error):
        """
        Pasa al formulario los errores que informó el modelo al guardar, cada
        uno en su dato (los generales, arriba del formulario). Hace falta
        aunque el formulario ya validó todo: entre la validación y el guardado,
        otro usuario pudo registrar el mismo correo o dar de baja al proveedor.
        """
        if not hasattr(error, "error_dict"):
            self.add_error(None, error)
            return
        for campo, mensajes in error.message_dict.items():
            for mensaje in mensajes:
                self.add_error(campo if campo in self.fields else None, mensaje)


class ProveedorModificacionForm(ProveedorAltaForm):
    """
    Formulario de la modificación de un proveedor: los mismos datos del alta,
    salvo el correo, que no se modifica. Un correo que se envíe igual se
    ignora, porque el formulario no lo tiene.
    """

    class Meta(ProveedorAltaForm.Meta):
        fields = ["nombre_proveedor", "direccion_proveedor", "telefono_proveedor"]


class ConfirmacionContrasenaForm(forms.Form):
    """
    Le pide al usuario que vuelva a escribir su contraseña antes de dar de baja
    a un proveedor. La contraseña se compara con la guardada cifrada: nunca se
    descifra ni queda expuesta.
    """

    password = forms.CharField(
        strip=False,
        error_messages={"required": "La contraseña es obligatoria."},
    )

    def __init__(self, *args, usuario=None, **kwargs):
        # El usuario que hace la operación: su contraseña es la que se controla.
        self.usuario = usuario
        super().__init__(*args, **kwargs)

    def clean_password(self):
        password = self.cleaned_data["password"]
        if self.usuario is None or not self.usuario.check_password(password):
            raise ValidationError("La contraseña es incorrecta.")
        return password


# ---------------------------------------------------------------------------- gráfico de precios

CRITERIOS = [("nombre", "Nombre"), ("codigo", "Código")]
OFERTA_CAMBIADA = "La oferta cambió: vuelva a consultar el gráfico."
PRODUCTO_INEXISTENTE = "El producto no existe."


class BusquedaGraficoForm(forms.Form):
    """
    La búsqueda del producto del gráfico: el texto y el criterio (nombre o
    código). Llega en la dirección y puede escribirse a mano, así que ningún
    valor da error: el texto se toma sin los espacios de los extremos, y un
    criterio que no se puede validar es el nombre.
    """

    q = forms.CharField(required=False)
    criterio = forms.ChoiceField(choices=CRITERIOS, required=False)

    def filtros(self):
        self.is_valid()
        return {"q": "", "criterio": "nombre", **{k: v for k, v in self.cleaned_data.items() if v}}


class ProductoGraficoForm(forms.Form):
    """
    El producto del gráfico: un empaquetado activo (los fraccionados no tienen
    precio de compra).
    """

    producto = forms.ModelChoiceField(
        queryset=ProductoEmpaquetado.objects.filter(baja=False),
        error_messages={"invalid_choice": PRODUCTO_INEXISTENTE, "invalid": PRODUCTO_INEXISTENTE},
    )


def oferta_vigente(item_pk, producto):
    """
    La oferta (el item del catálogo) con ese id, si sigue sirviendo para ese
    producto: el mismo código, de un proveedor activo y con precio. Si no, None.
    """
    return (
        ItemCatalogoPrecios.objects.select_related("catalogo__proveedor")
        .filter(
            pk=item_pk,
            cod_producto=producto.cod_producto,
            catalogo__proveedor__baja=False,
            precio_compra__gt=0,
        )
        .first()
    )


def aviso_del_nombre(producto, oferta):
    """
    Por qué no se puede usar el nombre del catálogo para el producto, o None si
    se puede: igual al del producto o más largo que el máximo (vacío no puede
    estar: el nombre del catálogo es obligatorio).
    """
    nombre = (oferta.nombre_producto or "").strip()
    if nombre == producto.nombre:
        return "El nombre del producto ya es igual al del catálogo"
    # El nombre de un empaquetado se ingresa con hasta 89 caracteres, para que el
    # de su fraccionado (" - a granel") no pase de 100.
    if len(nombre) > 89:
        return "El nombre del producto en el catálogo supera los 89 caracteres."
    return None


class AplicarPrecioForm(forms.Form):
    """
    Aplicar un precio del gráfico: viajan solo la oferta (el item del
    catálogo), el producto y el precio que se le mostró al usuario, para
    comparar; el precio y el nombre que se aplican se leen del catálogo. Al
    aceptar, si la oferta ya no es la que se mostró (otro precio, otro
    catálogo o el proveedor dado de baja), se rechaza.
    """

    item = forms.IntegerField()
    producto = forms.IntegerField()
    precio_confirmado = forms.DecimalField(required=False, max_digits=10, decimal_places=2)
    modificar_nombre = forms.BooleanField(required=False)

    def __init__(self, *args, al_aplicar=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.al_aplicar = al_aplicar
        self.producto_elegido = None
        self.oferta = None

    def clean(self):
        datos = super().clean()
        producto = ProductoEmpaquetado.objects.filter(pk=datos.get("producto")).first()
        if producto is None:
            raise ValidationError(PRODUCTO_INEXISTENTE)
        if producto.baja:
            raise ValidationError("El producto está dado de baja.")
        oferta = oferta_vigente(datos.get("item"), producto)
        if oferta is None:
            raise ValidationError(OFERTA_CAMBIADA)
        if self.al_aplicar and datos.get("precio_confirmado") != oferta.precio_compra:
            raise ValidationError(OFERTA_CAMBIADA)
        self.producto_elegido, self.oferta = producto, oferta
        return datos

    def nombre_a_aplicar(self):
        """El nombre del catálogo, si se marcó la casilla y se puede usar; si no, None."""
        if self.cleaned_data.get("modificar_nombre") and not aviso_del_nombre(
            self.producto_elegido, self.oferta
        ):
            return self.oferta.nombre_producto.strip()
        return None


# ---------------------------------------------------------------------- consultas

PROVEEDOR_INEXISTENTE = "El proveedor no existe."


class FiltroConsultasForm(forms.Form):
    """
    La búsqueda y el filtro de la lista de consultas: el texto buscado en el
    código y el estado. Llegan en la dirección y pueden escribirse a mano, así
    que ningún valor da error: el texto se toma sin los espacios de los
    extremos, y un valor que no se puede validar no restringe.
    """

    q = forms.CharField(required=False)
    estado = forms.ChoiceField(choices=Consulta.Estado.choices, required=False)

    def filtros(self):
        """La búsqueda y el estado validados; lo que no se pudo validar, vacío."""
        self.is_valid()
        return {"q": "", "estado": "", **self.cleaned_data}


class ProveedoresConsultaForm(forms.Form):
    """
    Los proveedores elegidos para la consulta: al menos uno, todos activos.
    Quedan ordenados por nombre.
    """

    proveedores = forms.ModelMultipleChoiceField(
        queryset=Proveedor.objects.filter(baja=False).order_by("nombre_proveedor", "pk"),
        error_messages={
            "required": "Debe seleccionar al menos un proveedor.",
            "invalid_choice": PROVEEDOR_INEXISTENTE,
            "invalid_pk_value": PROVEEDOR_INEXISTENTE,
        },
    )

    def elegidos(self):
        """
        Los ids de los proveedores enviados que se pueden consultar: los que la
        ventana vuelve a mostrar marcados cuando hay un error.
        """
        enviados = [valor for valor in self.data.getlist("proveedores") if valor.isdigit()]
        return set(
            Proveedor.objects.filter(pk__in=enviados, baja=False).values_list("pk", flat=True)
        )


class ConsultaForm(ProveedoresConsultaForm):
    """
    Los datos de la consulta: los proveedores, la lista de productos con sus
    cantidades (dos listas en el mismo orden, una fila por producto) y el
    mensaje.

    Cada fila se controla por separado y guarda su error, para mostrarlo en su
    fila. Un producto que no existe, está dado de baja o no es un empaquetado se
    quita de la lista y se informa arriba; uno repetido se cuenta una vez.
    """

    productos = forms.Field(required=False)
    cantidades = forms.Field(required=False)
    mensaje = forms.CharField(
        max_length=200,
        error_messages={
            "required": "El mensaje es obligatorio.",
            "max_length": "El mensaje no puede superar los 200 caracteres.",
        },
    )

    # Al agregar un producto, las cantidades todavía no se controlan.
    controlar_cantidades = True

    @staticmethod
    def error_de_cantidad(texto):
        """Por qué la cantidad escrita no sirve, o None si sirve (un entero de 1 a 100.000)."""
        if not texto:
            return "La cantidad es obligatoria."
        if not re.fullmatch(r"-?[0-9]+", texto):
            return "La cantidad debe ser un número entero."
        cantidad = int(texto)
        if cantidad < 1:
            return "La cantidad debe ser al menos 1."
        if cantidad > 100000:
            return "La cantidad no puede superar 100.000."
        return None

    def clean(self):
        datos = super().clean()
        claves = self.data.getlist("productos")
        cantidades = self.data.getlist("cantidades")
        vigentes = ProductoEmpaquetado.objects.filter(baja=False).in_bulk(
            [int(clave) for clave in claves if clave.isdigit()]
        )
        self.filas = []
        quitados = False
        for posicion, clave in enumerate(claves):
            producto = vigentes.get(int(clave)) if clave.isdigit() else None
            if producto is None:
                quitados = True
                continue
            if any(fila["producto"] == producto for fila in self.filas):
                continue
            texto = cantidades[posicion].strip() if posicion < len(cantidades) else ""
            error = self.error_de_cantidad(texto) if self.controlar_cantidades else None
            self.filas.append({"producto": producto, "cantidad": texto, "error": error})

        if quitados:
            self.add_error(None, PRODUCTO_INEXISTENTE)
        elif not self.filas and self.controlar_cantidades:
            self.add_error(None, "Debe seleccionar al menos un producto.")
        if any(fila["error"] for fila in self.filas):
            # El detalle va en cada fila; esto solo marca el formulario como inválido.
            self.add_error("cantidades", "Hay cantidades que corregir.")
        return datos

    def productos_elegidos(self):
        """Los productos de la lista con sus cantidades, como los recibe la consulta."""
        return [(fila["producto"], int(fila["cantidad"])) for fila in self.filas]

    def datos_validados(self):
        """Lo que viaja oculto hasta "Confirmar" y vuelve con "Cancelar"."""
        return {
            "proveedores": [proveedor.pk for proveedor in self.cleaned_data["proveedores"]],
            "productos": [fila["producto"].pk for fila in self.filas],
            "cantidades": [str(int(fila["cantidad"])) for fila in self.filas],
            "mensaje": self.cleaned_data["mensaje"],
        }


class AgregarProductoConsultaForm(ConsultaForm):
    """
    Agrega a la lista el producto elegido en las sugerencias, por su código,
    con la cantidad en 1. Recibe también lo que ya tenía la ventana: las
    cantidades escritas se conservan sin controlarlas, y el mensaje no se
    controla. Si el producto elegido no existe, está dado de baja o no es un
    empaquetado, o ya está en la lista, lo informa y no lo agrega.
    """

    mensaje = forms.CharField(required=False)
    cod_producto = forms.CharField(required=False)
    controlar_cantidades = False

    def clean(self):
        datos = super().clean()
        producto = ProductoEmpaquetado.objects.filter(
            cod_producto=datos.get("cod_producto", ""), baja=False
        ).first()
        if producto is None:
            if PRODUCTO_INEXISTENTE not in self.non_field_errors():
                self.add_error(None, PRODUCTO_INEXISTENTE)
        elif any(fila["producto"] == producto for fila in self.filas):
            self.add_error(None, "El producto ya está en la lista.")
        else:
            self.filas.append({"producto": producto, "cantidad": "1", "error": None})
        return datos


class BusquedaProductoConsultaForm(forms.Form):
    """
    El texto del buscador de productos de la consulta, sin los espacios de los
    extremos. Uno que no se puede validar es como el buscador vacío.
    """

    busqueda = forms.CharField(required=False)

    def termino(self):
        self.is_valid()
        return self.cleaned_data.get("busqueda", "")


# ############################################################################
# RESPUESTA DEL PROVEEDOR
# ############################################################################


class RespuestaConsultaForm(forms.Form):
    """
    Lo que envía la página de la respuesta del proveedor: por cada producto de
    la consulta, el botón marcado (`disponible_<código>`, "si" o "no"; sin
    marcar no llega) y el precio unitario escrito (`precio_<código>`).

    Se arma con los productos de la respuesta. El precio de un producto
    marcado "No" se ignora, y los datos que el formulario no tiene también:
    los totales los calcula el sistema. Validado, deja en cleaned_data los
    productos respondidos ({código: (disponible, precio unitario)}), como los
    recibe RespuestaProveedor.responder.
    """

    def __init__(self, productos, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.productos = productos
        for item in productos:
            codigo = item.producto.cod_producto
            self.fields[f"disponible_{codigo}"] = forms.ChoiceField(
                required=False,
                choices=[("si", "Sí"), ("no", "No")],
                error_messages={"invalid_choice": "Indicá si tenés disponible el producto."},
            )
            self.fields[f"precio_{codigo}"] = forms.CharField(required=False)

    def clean(self):
        datos = super().clean()
        items = {}
        suma = Decimal("0")
        for item in self.productos:
            codigo = item.producto.cod_producto
            if self.has_error(f"disponible_{codigo}"):
                continue
            marca = datos.get(f"disponible_{codigo}")
            if not marca:
                self.add_error(f"disponible_{codigo}", "Indicá si tenés disponible el producto.")
                continue
            if marca == "no":
                items[codigo] = (False, None)
                continue
            texto = datos.get(f"precio_{codigo}", "").strip()
            try:
                precio = Decimal(texto) if texto else None
            except InvalidOperation:
                self.add_error(f"precio_{codigo}", "El precio unitario debe ser un número.")
                continue
            error = error_del_precio(precio, item.cant_solicitada)
            if error:
                self.add_error(f"precio_{codigo}", error)
                continue
            items[codigo] = (True, precio)
            suma += precio * item.cant_solicitada
        if not self.errors and suma > Decimal("99999999.99"):
            raise ValidationError("El total de la respuesta no puede superar 99.999.999,99.")
        datos["items"] = items
        return datos


# ############################################################################
# LAS COLUMNAS DEL CATÁLOGO
# ############################################################################


class ColumnasCatalogoForm(forms.Form):
    """
    La ventana para elegir las columnas del catálogo: la referencia firmada al
    archivo temporal y, para el código, el nombre y el precio, el número de su
    columna (desde 1), elegido en un desplegable.

    Validado, deja en cleaned_data las columnas ({"codigo": 3, "nombre": 2,
    "precio": 5}); y en el formulario, lo que lleva la referencia, el temporal
    (ruta y archivo) y la muestra del archivo, que la ventana vuelve a mostrar
    si hay errores.
    """

    catalogo_temporal = forms.CharField(required=False, widget=forms.HiddenInput)
    columna_codigo = forms.CharField(required=False)
    columna_nombre = forms.CharField(required=False)
    columna_precio = forms.CharField(required=False)

    def clean_catalogo_temporal(self):
        """El temporal de la referencia y la muestra de su archivo."""
        referencia = self.cleaned_data.get("catalogo_temporal")
        self.referencia = self.temporal = self.muestra = None
        datos, ruta, archivo = abrir_temporal(referencia)
        try:
            self.muestra = muestra_del_catalogo(archivo)
        except ValidationError as error:
            raise ValidationError(NO_DISPONIBLE) from error
        self.referencia = datos
        self.temporal = {"ruta": ruta, "archivo": archivo}
        return referencia

    def clean(self):
        datos = super().clean()
        if self.muestra is None:
            return datos
        ancho = len(self.muestra[0])
        columnas = {}
        for dato, nombre in (("codigo", "código"), ("nombre", "nombre"), ("precio", "precio")):
            valor = (datos.get(f"columna_{dato}") or "").strip()
            if not re.fullmatch(r"[0-9]{1,4}", valor) or not 1 <= int(valor) <= ancho:
                self.add_error(f"columna_{dato}", f"Seleccione la columna del {nombre}.")
            else:
                columnas[dato] = int(valor)
        if len(columnas) == 3 and len(set(columnas.values())) < 3:
            raise ValidationError("Cada dato debe estar en una columna distinta.")
        datos["columnas"] = columnas
        return datos


# ############################################################################
# LA EDICIÓN MANUAL DEL CATÁLOGO
# ############################################################################


class EdicionCatalogoForm(forms.Form):
    """
    Lo que envía el modo edición del catálogo: solo las filas cambiadas, en
    listas paralelas (`fila`, el código del proveedor; `cod_producto`, `nombre`
    y `precio`, lo nuevo; `antes_cod_producto`, `antes_nombre` y
    `antes_precio`, lo que mostraba la pantalla).

    Controla solo la forma de lo enviado: las listas del mismo largo, sin filas
    repetidas y con precios que se puedan leer (el navegador manda el precio
    con punto decimal, o vacío). Si no, lo enviado está alterado y se trata
    como un catálogo que cambió. Los datos de cada fila los controla el
    catálogo (revisar_cambios). Validado, deja en cleaned_data los cambios y lo
    mostrado, como los recibe CatalogoPrecios.modificar_filas.
    """

    def clean(self):
        datos = super().clean()
        listas = [
            self.data.getlist(nombre)
            for nombre in (
                "fila",
                "cod_producto",
                "nombre",
                "precio",
                "antes_cod_producto",
                "antes_nombre",
                "antes_precio",
            )
        ]
        cambio = ValidationError(
            "El catálogo cambió mientras lo editaba: revise los datos y vuelva a confirmar.",
            code="cambio",
        )
        if len({len(lista) for lista in listas}) != 1 or len(set(listas[0])) != len(listas[0]):
            raise cambio

        def precio(texto, obligatorio):
            texto = (texto or "").strip()
            if not texto and not obligatorio:
                return None
            try:
                valor = Decimal(texto)
            except InvalidOperation:
                raise cambio from None
            if not valor.is_finite():
                raise cambio
            return valor

        cambios, mostrados = {}, {}
        for fila, cod, nombre, nuevo, antes_cod, antes_nombre, antes in zip(*listas):
            cambios[fila] = (cod, nombre, precio(nuevo, obligatorio=False))
            mostrados[fila] = (antes_cod, antes_nombre, precio(antes, obligatorio=True))
        datos["cambios"] = cambios
        datos["mostrados"] = mostrados
        return datos
