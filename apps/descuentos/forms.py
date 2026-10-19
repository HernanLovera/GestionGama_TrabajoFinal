"""
Formularios del módulo de Descuentos — Gestión Gama.
"""

import json  # noqa
from django import forms
from django.core.exceptions import ValidationError
from django.db import models
from datetime import date, datetime  # noqa
from django.db import transaction
from apps.inventario.models import Producto
import re  # noqa
from .models import YEAR_REFERENCIA, DescuentoExpiracion, DescuentoPlazo, Lote

PATRON_FECHA = re.compile(r"^(\d{1,2})[/-](\d{1,2})$")


def buscar_productos(termino, limite=8):
    """
    Busca entre los productos activos los que coinciden con un nombre o
    un código.

    Alimenta el selector de los formularios de descuento. Se consulta al
    servidor en lugar de filtrar una lista ya cargada en el navegador
    porque el inventario puede tener cientos de productos: enviarlos todos
    cada vez que se abre el modal sería costoso, y esa lista quedaría
    desactualizada si otro usuario diera de alta un producto mientras
    tanto.

    La búsqueda cubre nombre y código a la vez, porque en el mostrador
    puede tenerse a mano cualquiera de los dos.

    Con Producto como tabla real basta con una sola consulta. Antes había
    que recorrer los dos modelos por separado y armar un identificador
    "tipo-pk" para distinguir de cuál venía cada resultado; ahora alcanza
    con la clave primaria.
    """
    if not termino:
        return []

    filtro = models.Q(nombre__icontains=termino) | models.Q(codigo__icontains=termino)

    productos = Producto.objects.filter(activo=True).filter(filtro).order_by("nombre")

    return [
        {
            "identificador": str(producto.pk),
            "nombre": producto.nombre,
            "codigo": producto.codigo,
            "precio_venta": producto.precio_venta,
            "tipo": producto.tipo_producto,
            "stock": int(producto.cantidad_stock),
        }
        for producto in productos[:limite]
    ]


def resolver_producto(identificador):
    """
    Convierte una clave primaria en la instancia real del producto.

    Lanza ValueError si el identificador viene mal formado: el valor viaja
    en un campo oculto y nada impide que se altere antes de enviarse.

    Devuelve None si el producto no existe o está dado de baja. Es quien
    llama el que decide qué hacer con ese caso: en el alta es un error de
    validación, mientras que al rearmar la vista de un formulario con
    errores conviene descartarlo en silencio.
    """
    try:
        clave = int(str(identificador).strip())
    except (TypeError, ValueError):
        raise ValueError("Identificador de producto inválido.")

    return Producto.objects.filter(pk=clave, activo=True).first()


def parsear_dia_mes(texto, etiqueta):
    """
    Convierte un texto con formato "DD/MM" en una tupla (día, mes).

    Se valida que la fecha exista de verdad en el calendario, no solo que
    los números estén en rango: el 31 de febrero pasa cualquier validación
    por separado y sin embargo no existe.

    La comprobación se hace contra un año bisiesto, para que el 29 de
    febrero también se acepte: en esos años el plazo debe seguir
    aplicándose con normalidad.

    Args:
        texto: valor ingresado por el usuario.
        etiqueta: nombre del campo, para el mensaje de error.

    Returns:
        tuple: (día, mes) como enteros.

    Raises:
        ValidationError: si el formato es incorrecto o la fecha no existe.
    """
    coincidencia = PATRON_FECHA.match(texto.strip())

    if not coincidencia:
        raise ValidationError(
            f"Ingrese la fecha de {etiqueta} en formato DD/MM, por ejemplo 15/06."
        )

    dia, mes = int(coincidencia.group(1)), int(coincidencia.group(2))

    try:
        date(YEAR_REFERENCIA, mes, dia)
    except ValueError:
        raise ValidationError(
            f"La fecha de {etiqueta} no existe: {dia:02d}/{mes:02d} " f"no es un día válido."
        )

    return dia, mes


def parsear_lotes(crudo):
    """
    Valida un JSON con lotes y devuelve la lista ya convertida en
    diccionarios.

    Se usa tanto en el alta del descuento como en la pantalla de gestión
    de lotes: las reglas son las mismas en los dos lugares, solo cambia el
    momento en que se invocan.

    Una lista vacía NO se rechaza: un descuento sin lotes es válido, y
    permite dejarlo preparado antes de que llegue la mercadería.

    Cada lote se valida por separado: la fecha tiene que existir y estar
    en el futuro, y la cantidad tiene que ser positiva. Un lote que vence
    hoy se rechaza igual que uno ya vencido: el descuento existe para dar
    margen de venta, y ese margen ya se agotó.
    """
    if not crudo:
        return []

    try:
        datos = json.loads(crudo)
    except json.JSONDecodeError:
        raise ValidationError("Los lotes cargados no tienen un formato válido.")

    if not isinstance(datos, list):
        raise ValidationError("Los lotes cargados no tienen un formato válido.")

    hoy = date.today()
    fechas_vistas = set()
    lotes_validados = []

    for entrada in datos:
        if not isinstance(entrada, dict):
            raise ValidationError("Uno de los lotes no tiene un formato válido.")

        # ---- Fecha ----
        try:
            fecha = datetime.strptime(entrada.get("fecha", ""), "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise ValidationError("Uno de los lotes tiene una fecha de expiración inválida.")

        if fecha <= hoy:
            raise ValidationError(
                f"El lote con vencimiento {fecha:%d/%m/%Y} no es válido: "
                f"la fecha debe ser posterior a hoy."
            )

        # Dos lotes con la misma fecha representarían la misma partida
        # cargada dos veces. Sumarlos en uno solo es más claro que dejar dos
        # filas idénticas.
        if fecha in fechas_vistas:
            raise ValidationError(
                f"Hay dos lotes con el mismo vencimiento "
                f"({fecha:%d/%m/%Y}). Cárguelos como uno solo."
            )

        fechas_vistas.add(fecha)

        # ---- Cantidad ----
        try:
            cantidad = int(entrada.get("cantidad", 0))
        except (ValueError, TypeError):
            raise ValidationError("Uno de los lotes tiene una cantidad inválida.")

        if cantidad < 1:
            raise ValidationError("La cantidad de cada lote debe ser de al menos una unidad.")

        lotes_validados.append({"fecha": fecha, "cantidad": cantidad})

    return lotes_validados


class DescuentoPlazoForm(forms.ModelForm):
    """
    Formulario para dar de alta un descuento por plazo.

    Las fechas se cargan como texto en formato DD/MM en vez de con un
    selector de calendario, porque el plazo no tiene año: un calendario
    obligaría a elegir uno, y eso daría a entender que el descuento vale
    solo para esa fecha puntual.
    """

    fecha_inicio = forms.CharField(
        label="Día de inicio",
        max_length=5,
        error_messages={"required": "Ingrese el día de inicio."},
    )
    fecha_fin = forms.CharField(
        label="Día de finalización",
        max_length=5,
        error_messages={"required": "Ingrese el día de finalización."},
    )

    # Campo que no pertenece al modelo: recibe los identificadores del selector,
    # como "3,7,12". Con Producto como tabla real basta la clave primaria: ya
    # no hace falta el compuesto "tipo-pk" que distinguía de qué modelo venía.
    productos_afectados = forms.CharField(
        label="Productos",
        required=False,
        widget=forms.HiddenInput,
    )

    class Meta:
        model = DescuentoPlazo
        fields = ["nombre", "porcentaje_desc"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje_desc": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta los espacios sobrantes al principio y al final del nombre."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje_desc(self):
        """
        Comprueba que el porcentaje tenga sentido comercial.

        Un 0% no descontaría nada, y un 100% regalaría el producto:
        ninguno de los dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje_desc"]

        if porcentaje < 1 or porcentaje > 99:
            raise ValidationError("El descuento debe estar entre 1% y 99%.")

        return porcentaje

    def clean_fecha_inicio(self):
        """
        Valida el formato de la fecha de inicio y la devuelve como una
        tupla (día, mes).

        Se devuelve la tupla en lugar del texto original porque save() la
        necesita así: asignar los valores a self.instance desde acá no
        funcionaría, porque ModelForm reconstruye la instancia después de
        correr los clean_* y descartaría lo que se le hubiera asignado
        antes.
        """
        return parsear_dia_mes(self.cleaned_data["fecha_inicio"], "inicio")

    def clean_fecha_fin(self):
        """
        Valida el formato de la fecha de fin y la devuelve como una tupla
        (día, mes), igual que clean_fecha_inicio.
        """
        return parsear_dia_mes(self.cleaned_data["fecha_fin"], "finalización")

    def clean_productos_afectados(self):
        """
        Traduce los identificadores que llegan del selector a instancias
        reales de producto.

        Se exige al menos un producto: la lista ya no se puede editar
        después de creado el descuento, así que un alta sin productos lo
        dejaría sin ninguna forma de asignarle alcance más adelante.

        Los identificadores duplicados se descartan en silencio: el
        selector ya impide agregar el mismo producto dos veces, así que un
        duplicado solo puede llegar de un envío manipulado, y descartarlo
        produce el mismo resultado que el usuario esperaba de todos modos.
        """
        crudo = self.cleaned_data.get("productos_afectados", "").strip()

        self.productos_elegidos = []

        vistos = set()

        for identificador in crudo.split(","):
            identificador = identificador.strip()

            if not identificador or identificador in vistos:
                continue

            vistos.add(identificador)

            try:
                producto = resolver_producto(identificador)
            except ValueError:
                raise ValidationError("Uno de los productos elegidos no es válido.")

            if producto is None:
                raise ValidationError("Uno de los productos elegidos ya no está disponible.")

            self.productos_elegidos.append(producto)

        if not self.productos_elegidos:
            raise ValidationError("Debe seleccionar al menos un producto.")

        return crudo

    def save(self, commit=True):
        """
        Guarda el descuento junto con sus fechas y sus productos.

        Las fechas se asignan acá y no en los clean_*, porque ModelForm
        reconstruye self.instance a partir de los campos de Meta.fields
        después de validarlos, y cualquier valor que se hubiera escrito
        antes se perdería en ese proceso.

        Las relaciones de muchos a muchos exigen que el registro ya exista
        antes de poder asignarlas: no hay dónde apuntar hasta que el
        descuento tiene clave primaria. Por eso primero se guarda el
        descuento y después se le asignan los productos.
        """
        descuento = super().save(commit=False)

        descuento.dia_inicio, descuento.mes_inicio = self.cleaned_data["fecha_inicio"]
        descuento.dia_fin, descuento.mes_fin = self.cleaned_data["fecha_fin"]

        if commit:
            descuento.save()
            # set() reemplaza la lista entera en lugar de agregar a la
            # existente: lo que el usuario ve en pantalla es la lista
            # definitiva, así que un producto que quitó debe desaparecer.
            descuento.productos_afectados.set(self.productos_elegidos)

        return descuento


class DescuentoPlazoEditarForm(forms.ModelForm):
    """
    Formulario para editar un descuento por plazo que ya existe.

    Solo deja cambiar el nombre y el porcentaje; el resto de los datos
    —fechas y productos— se editan desde sus propias pantallas.
    """

    class Meta:
        model = DescuentoPlazo
        fields = ["nombre", "porcentaje_desc"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje_desc": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta los espacios sobrantes al principio y al final del nombre."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje_desc(self):
        """
        Comprueba que el porcentaje tenga sentido comercial.

        Un 0% no descontaría nada, y un 100% regalaría el producto:
        ninguno de los dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje_desc"]

        if porcentaje < 1 or porcentaje > 99:
            raise ValidationError("El descuento debe estar entre 1% y 99%.")

        return porcentaje

    def save(self, commit=True):
        """Guarda el descuento con el nombre y el porcentaje actualizados."""
        descuento = super().save(commit=False)

        if commit:
            descuento.save()

        return descuento


def buscar_productos_expirables(termino, limite=8):
    """
    Busca, entre los productos, los que pueden asociarse a un descuento
    por expiración.

    Tienen que cumplir tres condiciones a la vez:

      - Estar activos: uno dado de baja no debería recibir descuentos
        nuevos.
      - Tener fecha de vencimiento: sin ella no hay nada que anticipar.
      - No tener ya un descuento por expiración: dos descuentos sobre el
        mismo producto superpondrían sus ventanas de anticipación, y el
        sistema no tendría ningún criterio para elegir cuál aplicar.

    Ese último filtro se aplica acá, y no solo al validar el formulario,
    para que el producto ni siquiera llegue a aparecer entre las
    sugerencias: descubrir que no se puede elegir recién al intentar
    guardarlo sería una pérdida de tiempo evitable.
    """
    if not termino:
        return []

    filtro = models.Q(nombre__icontains=termino) | models.Q(codigo__icontains=termino)

    productos = (
        Producto.objects.filter(activo=True, es_expirable=True)
        .filter(filtro)
        .filter(descuento_expiracion__isnull=True)
        .order_by("nombre")
    )

    return [
        {
            "identificador": str(producto.pk),
            "nombre": producto.nombre,
            "codigo": producto.codigo,
            "precio_venta": producto.precio_venta,
            # El stock permite que el navegador impida cargar lotes por encima
            # de lo que hay. Es una comodidad: la verificación real la hace el
            # formulario del lado del servidor.
            "stock": int(producto.cantidad_stock),
            "tipo": producto.tipo_producto,
        }
        for producto in productos[:limite]
    ]


class DescuentoExpiracionForm(forms.ModelForm):
    """
    Formulario para dar de alta un descuento por expiración junto con sus
    lotes (RF-09).

    LOS LOTES VIAJAN COMO JSON

    Se cargan en el navegador antes de enviar el formulario, así que
    llegan al servidor como una lista serializada dentro de un campo
    oculto. La alternativa —un formset de Django— exigiría que cada lote
    existiera como fila del formulario desde el principio, y acá es el
    usuario quien decide sobre la marcha cuántos lotes cargar.

    El formato es una lista de objetos con fecha y cantidad:

        [{"fecha": "2026-12-31", "cantidad": 50}, ...]
    """

    producto = forms.CharField(
        label="Producto asociado",
        error_messages={"required": "Seleccione el producto al que aplicar el descuento."},
    )

    lotes = forms.CharField(
        label="Lotes",
        required=False,
        widget=forms.HiddenInput,
    )

    class Meta:
        model = DescuentoExpiracion
        fields = ["nombre", "porcentaje_desc", "dias_anticipacion"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje_desc": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
            "dias_anticipacion": {
                "required": "Ingrese los días de anticipación.",
                "invalid": "Los días deben ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta los espacios sobrantes al principio y al final del nombre."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje_desc(self):
        """
        Comprueba que el porcentaje tenga sentido comercial.

        Un 0% no descontaría nada, y un 100% regalaría el producto:
        ninguno de los dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje_desc"]

        if porcentaje < 1 or porcentaje > 99:
            raise ValidationError("El descuento debe estar entre 1% y 99%.")

        return porcentaje

    def clean_dias_anticipacion(self):
        """
        Comprueba que la ventana de anticipación sea razonable.

        Menos de un día no daría margen para vender nada. Más de un año
        significaría que el descuento rige prácticamente siempre, lo que
        equivale a una rebaja permanente y correspondería, en realidad, a
        un descuento común.
        """
        dias = self.cleaned_data["dias_anticipacion"]

        if dias < 1 or dias > 365:
            raise ValidationError(
                "La anticipación debe ser de al menos un día y no puede superar los 365."
            )

        return dias

    def clean_producto(self):
        """
        Traduce el identificador que llega del buscador a una instancia
        real de producto.

        Verifica además las dos condiciones que el buscador ya filtra: que
        el producto tenga vencimiento y que no tenga ya otro descuento por
        expiración. Se repiten acá porque el identificador viaja en un
        campo oculto, y nada impide que se altere antes de enviarse.
        """
        identificador = self.cleaned_data["producto"]

        try:
            producto = resolver_producto(identificador)
        except ValueError:
            raise ValidationError("El producto seleccionado no es válido.")

        if producto is None:
            raise ValidationError("El producto seleccionado ya no está disponible.")

        if not producto.es_expirable:
            raise ValidationError("El producto elegido no tiene fecha de vencimiento.")

        # hasattr y no una consulta: la relación es uno a uno, así que Django
        # resuelve la existencia sin ir a la base más de una vez.
        if hasattr(producto, "descuento_expiracion"):
            if producto.descuento_expiracion.pk != self.instance.pk:
                raise ValidationError(
                    "Ese producto ya tiene un descuento por expiración. "
                    "Elimine el existente antes de crear uno nuevo."
                )

        # Se guarda en la instancia para que el clean() del modelo, que corre
        # después, tenga la relación ya cargada.
        self.instance.producto = producto

        return identificador

    def clean_lotes(self):
        """Traduce el JSON de los lotes a una lista de diccionarios ya validados."""
        crudo = self.cleaned_data.get("lotes", "").strip()
        self.lotes_validados = parsear_lotes(crudo)
        return crudo

    def save(self, commit=True):
        """
        Guarda el descuento y, a continuación, sus lotes.

        Los lotes son registros aparte con una clave foránea al descuento,
        así que este tiene que existir antes de poder crearlos: no hay
        dónde apuntar hasta que el descuento tiene clave primaria.

        bulk_create inserta todos los lotes en una sola consulta, en vez
        de una consulta por lote. Con tres o cuatro lotes la diferencia es
        mínima, pero es la forma correcta de hacerlo y no cuesta nada más
        escribirla así.
        """
        descuento = super().save(commit=commit)

        if commit:
            Lote.objects.bulk_create(
                [
                    Lote(
                        descuento=descuento,
                        fecha_expiracion=lote["fecha"],
                        cantidad=lote["cantidad"],
                    )
                    for lote in self.lotes_validados
                ]
            )

        return descuento

    def clean(self):
        """
        Comprueba que los lotes cargados no superen el stock real del
        producto.

        Cada lote representa mercadería física que está en el almacén, así
        que la suma de todos no puede exceder lo que hay. Sin este límite,
        el sistema podría afirmar que hay cuarenta unidades por vencer
        cuando en el estante en realidad quedan treinta.

        La comprobación va acá y no en clean_lotes porque necesita el
        producto, que se limpia en otro método: los clean_* corren en el
        orden en que los campos fueron declarados, y este método corre
        recién después de todos ellos.
        """
        datos = super().clean()

        # Sin lotes_validados, clean_lotes() ya falló y su propio error de
        # campo quedó reportado: no hay nada válido contra qué comparar.
        if not hasattr(self, "lotes_validados"):
            return datos

        # Sin producto no hay stock contra el cual comparar, y el error de
        # campo obligatorio ya quedó reportado por clean_producto.
        if not self.instance.producto_id:
            return datos

        producto = self.instance.producto

        total = sum(lote["cantidad"] for lote in self.lotes_validados)
        disponible = int(producto.cantidad_stock)

        if total > disponible:
            self.add_error(
                "lotes",
                f"Los lotes suman {total} unidades, pero {producto.nombre} "
                f"tiene {disponible} en stock. Reduzca las cantidades o "
                f"actualice el inventario.",
            )

        return datos


class DescuentoExpiracionEditarForm(forms.ModelForm):
    """
    Formulario para editar un descuento por expiración que ya existe
    (RF-09).

    Solo permite cambiar el nombre, el porcentaje y los días de
    anticipación.

    El producto asociado no se edita: cambiarlo equivaldría a crear un
    descuento distinto, y dejaría los lotes ya cargados apuntando a una
    mercadería que ya no les corresponde. Quien necesite moverlo tiene que
    eliminar este descuento y crear uno nuevo, que es una secuencia más
    explícita sobre lo que en realidad está pasando.

    Los lotes tampoco se editan desde acá: se gestionan desde su propia
    pantalla, porque agregarlos y quitarlos es una operación de otra
    naturaleza.
    """

    class Meta:
        model = DescuentoExpiracion
        fields = ["nombre", "porcentaje_desc", "dias_anticipacion"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje_desc": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
            "dias_anticipacion": {
                "required": "Ingrese los días de anticipación.",
                "invalid": "Los días deben ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta los espacios sobrantes al principio y al final del nombre."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje_desc(self):
        """
        Comprueba que el porcentaje tenga sentido comercial.

        Un 0% no descontaría nada, y un 100% regalaría el producto:
        ninguno de los dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje_desc"]

        if porcentaje < 1 or porcentaje > 99:
            raise ValidationError("El descuento debe estar entre 1% y 99%.")

        return porcentaje

    def clean_dias_anticipacion(self):
        """
        Comprueba que la ventana de anticipación sea razonable.

        Menos de un día no daría margen para vender nada. Más de un año
        significaría que el descuento rige prácticamente siempre, lo que
        equivale a una rebaja permanente y correspondería, en realidad, a
        un descuento común.
        """
        dias = self.cleaned_data["dias_anticipacion"]

        if dias < 1 or dias > 365:
            raise ValidationError(
                "La anticipación debe ser de al menos un día y no puede superar los 365."
            )

        return dias


class LotesForm(forms.Form):
    """
    Formulario para gestionar los lotes de un descuento por expiración
    (RF-09).

    No es un ModelForm: no edita un solo registro sino una colección
    entera. Lo que el usuario deja en pantalla es la lista definitiva de
    lotes, así que al guardar se reemplazan todos de una vez, en lugar de
    modificarlos uno por uno.

    Ese enfoque —borrar y recrear— es más simple que ponerse a rastrear
    cuáles lotes se agregaron, cuáles se quitaron y cuáles siguen igual. La
    contrapartida es que los lotes cambian de clave primaria en cada
    guardado, algo que no importa porque nada externo los referencia.

    Los lotes llegan como JSON en un campo oculto, igual que en el alta.
    """

    lotes = forms.CharField(
        label="Lotes",
        required=False,
        widget=forms.HiddenInput,
    )

    def __init__(self, *args, descuento=None, **kwargs):
        """
        Guarda el descuento cuyos lotes se están editando.

        Se recibe como parámetro, en vez de sacarlo de la petición dentro
        del formulario, para que este no dependa del ciclo de request y
        se pueda probar por separado.
        """
        self.descuento = descuento
        super().__init__(*args, **kwargs)

        # Precarga los lotes actuales en el formato que espera el selector.
        if descuento is not None and not self.is_bound:
            self.fields["lotes"].initial = json.dumps(
                [
                    {
                        "fecha": lote.fecha_expiracion.isoformat(),
                        "cantidad": lote.cantidad,
                    }
                    for lote in descuento.lotes.all()
                ]
            )

    def clean_lotes(self):
        """Traduce el JSON de los lotes a una lista de diccionarios ya validados."""
        crudo = self.cleaned_data.get("lotes", "").strip()
        self.lotes_validados = parsear_lotes(crudo)
        return crudo

    def clean(self):
        """
        Comprueba que los lotes cargados no superen el stock real del
        producto.

        Cada lote representa mercadería física del almacén, así que la
        suma de todos no puede exceder lo que hay. Sin este límite, el
        sistema podría afirmar que hay cuarenta unidades por vencer cuando
        en el estante en realidad quedan treinta.
        """
        datos = super().clean()

        # Sin lotes_validados, clean_lotes() ya falló y su propio error de
        # campo quedó reportado: no hay nada válido contra qué comparar.
        if not hasattr(self, "lotes_validados"):
            return datos

        if self.descuento is None:
            return datos

        producto = self.descuento.producto

        total = sum(lote["cantidad"] for lote in self.lotes_validados)
        disponible = int(producto.cantidad_stock)

        if total > disponible:
            self.add_error(
                "lotes",
                f"Los lotes suman {total} unidades, pero {producto.nombre} "
                f"tiene {disponible} en stock. Reduzca las cantidades o "
                f"actualice el inventario.",
            )

        return datos

    def guardar(self):
        """
        Reemplaza los lotes del descuento por los que se acaban de cargar.

        Se borran todos y se crean de nuevo, en lugar de calcular las
        diferencias entre lo viejo y lo nuevo. Rastrear cuáles se
        agregaron, cuáles se quitaron y cuáles cambiaron de cantidad sería
        más código para llegar al mismo resultado, y la cantidad de lotes
        por descuento siempre es baja.

        Todo ocurre dentro de una transacción, para que el descuento no
        pueda quedar sin lotes si la creación de los nuevos falla justo
        después de haber borrado los viejos.
        """
        with transaction.atomic():
            self.descuento.lotes.all().delete()

            Lote.objects.bulk_create(
                [
                    Lote(
                        descuento=self.descuento,
                        fecha_expiracion=lote["fecha"],
                        cantidad=lote["cantidad"],
                    )
                    for lote in self.lotes_validados
                ]
            )

        return self.descuento
