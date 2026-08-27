"""
Formularios del módulo de Descuentos — Gestión Gama.
"""

import json  # noqa
from django import forms
from django.core.exceptions import ValidationError
from django.db import models
from datetime import date, datetime  # noqa
from django.db import transaction
from apps.inventario.models import ProductoEmpaquetado, ProductoFraccionado
import re  # noqa
from .models import DescuentoNormal, ANIO_REFERENCIA, DescuentoPlazo, DescuentoExpiracion, Lote


PATRON_FECHA = re.compile(r"^(\d{1,2})[/-](\d{1,2})$")


def buscar_productos(termino, limite=8):
    """
    Busca productos activos por nombre o código, en ambos modelos.

    Alimenta el selector del formulario de alta. Se consulta el servidor en
    lugar de filtrar una lista ya cargada en el navegador porque el inventario
    puede tener cientos de productos: enviarlos todos en cada apertura del
    modal sería costoso, y la lista quedaría desactualizada si otro usuario
    diera de alta uno mientras tanto.

    La búsqueda cubre nombre y código a la vez: en el mostrador puede tenerse a
    mano cualquiera de los dos.

    Devuelve una lista de diccionarios y no de instancias porque combina dos
    modelos distintos. Cada entrada lleva un identificador compuesto por tipo y
    clave, que es lo que el formulario recibe y sabe resolver.
    """
    if not termino:
        return []

    filtro = models.Q(nombre__icontains=termino) | models.Q(codigo__icontains=termino)

    resultados = []

    for modelo, tipo in (
        (ProductoEmpaquetado, "empaquetado"),
        (ProductoFraccionado, "fraccionado"),
    ):
        for producto in modelo.objects.filter(activo=True).filter(filtro)[:limite]:
            resultados.append(
                {
                    "identificador": f"{tipo}-{producto.pk}",
                    "nombre": producto.nombre,
                    "codigo": producto.codigo,
                    "precio_venta": producto.precio_venta,
                    "tipo": tipo,
                }
            )

    # Se ordenan por nombre para que el listado combinado se lea de corrido, sin
    # que los empaquetados queden todos antes que los fraccionados.
    resultados.sort(key=lambda p: p["nombre"].lower())

    return resultados[:limite]


def resolver_producto(identificador):
    """
    Convierte un identificador "tipo-clave" en la instancia correspondiente.

    Devuelve una tupla (empaquetado, fraccionado) donde exactamente uno de los
    dos es None, lista para asignar a los campos del modelo.

    Lanza ValueError ante un identificador mal formado o inexistente: el valor
    viaja en un campo oculto y puede alterarse antes de enviarse.
    """
    try:
        tipo, clave = identificador.split("-")
        clave = int(clave)
    except (AttributeError, ValueError):
        raise ValueError("Identificador de producto inválido.")

    if tipo == "empaquetado":
        producto = ProductoEmpaquetado.objects.filter(pk=clave, activo=True).first()
        return producto, None

    if tipo == "fraccionado":
        producto = ProductoFraccionado.objects.filter(pk=clave, activo=True).first()
        return None, producto

    raise ValueError("Tipo de producto desconocido.")


class DescuentoNormalForm(forms.ModelForm):
    """
    Alta y edición de un descuento normal (RF-07).

    El producto no se elige desde un desplegable sino desde un buscador: con
    cientos de productos en el inventario, una lista desplegable sería
    inmanejable.

    Ese buscador entrega un identificador compuesto —"empaquetado-14"— que este
    formulario traduce a la relación correspondiente. La traducción vive acá y
    no en la vista para que el formulario pueda validarse de forma aislada.
    """

    # Campo que no pertenece al modelo: recibe el identificador del buscador.
    producto = forms.CharField(
        label="Producto",
        error_messages={"required": "Seleccione el producto al que aplicar el descuento."},
    )

    class Meta:
        model = DescuentoNormal
        fields = ["nombre", "porcentaje"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta espacios sobrantes de los extremos."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje(self):
        """
        Verifica que el porcentaje tenga sentido comercial.

        Cero no descontaría nada y cien regalaría el producto: ninguno de los
        dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje"]

        if porcentaje < 1:
            raise ValidationError("El descuento debe ser de al menos 1%.")

        if porcentaje > 99:
            raise ValidationError(
                "El descuento no puede llegar al 100%: el producto quedaría gratis."
            )

        return porcentaje

    def clean_producto(self):
        """Traduce el identificador del buscador a una instancia real."""
        identificador = self.cleaned_data["producto"]

        try:
            empaquetado, fraccionado = resolver_producto(identificador)
        except ValueError:
            raise ValidationError("El producto seleccionado no es válido.")

        if empaquetado is None and fraccionado is None:
            raise ValidationError("El producto seleccionado ya no está disponible.")

        # Se guardan en la instancia para que el clean() del modelo, que corre
        # después, tenga las relaciones ya cargadas.
        self.instance.producto_empaquetado = empaquetado
        self.instance.producto_fraccionado = fraccionado

        return identificador


class DescuentoNormalEditarForm(forms.ModelForm):
    """
    Modificación de un descuento normal existente (RF-07).

    Solo permite cambiar el nombre y el porcentaje. El producto alcanzado no se
    edita: cambiarlo equivaldría a crear un descuento distinto, y hacerlo desde
    una pantalla de edición ocultaría que el producto anterior dejó de tener
    esa oferta.

    Quien necesite mover un descuento a otro producto debe eliminar este y
    crear uno nuevo, que es una secuencia más explícita sobre lo que ocurre.
    """

    class Meta:
        model = DescuentoNormal
        fields = ["nombre", "porcentaje"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta espacios sobrantes de los extremos."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje(self):
        """
        Verifica que el porcentaje tenga sentido comercial.

        Cero no descontaría nada y cien regalaría el producto: ninguno de los
        dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje"]

        if porcentaje < 1:
            raise ValidationError("El descuento debe ser de al menos 1%.")

        if porcentaje > 99:
            raise ValidationError(
                "El descuento no puede llegar al 100%: el producto quedaría gratis."
            )

        return porcentaje


def parsear_dia_mes(texto, etiqueta):
    """
    Convierte un texto "DD/MM" en una tupla (día, mes).

    Se valida que la fecha exista en el calendario, no solo que los números
    estén en rango: el 31 de febrero pasa cualquier validación por separado y
    no existe.

    Se comprueba contra un año bisiesto para que el 29 de febrero se acepte:
    en esos años el plazo debe aplicarse.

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
        date(ANIO_REFERENCIA, mes, dia)
    except ValueError:
        raise ValidationError(
            f"La fecha de {etiqueta} no existe: {dia:02d}/{mes:02d} " f"no es un día válido."
        )

    return dia, mes


class DescuentoPlazoForm(forms.ModelForm):
    """
    Alta y edición de un descuento por plazo (RF-08).

    Las fechas se cargan como texto en formato DD/MM en lugar de con un
    selector de calendario, porque el plazo no tiene año: un calendario
    obligaría a elegir uno y sugeriría que el descuento vale solo esa vez.

    Los productos llegan como una lista de identificadores separados por comas,
    que es lo que arma el selector de la interfaz. El formulario los traduce a
    las dos relaciones del modelo.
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
    # como "empaquetado-3,fraccionado-7,empaquetado-12".
    productos = forms.CharField(
        label="Productos",
        required=False,
        widget=forms.HiddenInput,
    )

    class Meta:
        model = DescuentoPlazo
        fields = ["nombre", "porcentaje"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta espacios sobrantes de los extremos."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje(self):
        """
        Verifica que el porcentaje tenga sentido comercial.

        Cero no descontaría nada y cien regalaría el producto: ninguno de los
        dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje"]

        if porcentaje < 1:
            raise ValidationError("El descuento debe ser de al menos 1%.")

        if porcentaje > 99:
            raise ValidationError(
                "El descuento no puede llegar al 100%: el producto quedaría gratis."
            )

        return porcentaje

    def clean_fecha_inicio(self):
        """
        Valida el formato y devuelve la tupla (día, mes).

        Se devuelve la tupla en lugar del texto original porque save() la
        necesita: guardar los valores en self.instance desde acá no funcionaría,
        ya que ModelForm reconstruye la instancia después de los clean_* y
        descartaría lo asignado.
        """
        return parsear_dia_mes(self.cleaned_data["fecha_inicio"], "inicio")

    def clean_fecha_fin(self):
        """Valida el formato y devuelve la tupla (día, mes)."""
        return parsear_dia_mes(self.cleaned_data["fecha_fin"], "finalización")

    def clean_productos(self):
        """
        Traduce los identificadores del selector a instancias reales.

        NO se rechaza una lista vacía: un plazo sin productos es válido y útil.
        Permite dejar preparada la estructura del descuento y asignarle los
        productos más adelante, en lugar de tener que resolver todo de una vez.

        Los identificadores duplicados se descartan en silencio: el selector ya
        impide agregar el mismo producto dos veces, así que un duplicado solo
        puede llegar de un envío manipulado, y descartarlo produce el mismo
        resultado que el usuario esperaba.
        """
        crudo = self.cleaned_data.get("productos", "").strip()

        self.empaquetados = []
        self.fraccionados = []

        if not crudo:
            return crudo

        vistos = set()

        for identificador in crudo.split(","):
            identificador = identificador.strip()

            if not identificador or identificador in vistos:
                continue

            vistos.add(identificador)

            try:
                empaquetado, fraccionado = resolver_producto(identificador)
            except ValueError:
                raise ValidationError("Uno de los productos elegidos no es válido.")

            if empaquetado is not None:
                self.empaquetados.append(empaquetado)
            elif fraccionado is not None:
                self.fraccionados.append(fraccionado)
            else:
                raise ValidationError("Uno de los productos elegidos ya no está disponible.")

        return crudo

    def save(self, commit=True):
        """
        Guarda el descuento con sus fechas y productos.

        Las fechas se asignan acá y no en los clean_*: ModelForm reconstruye
        self.instance a partir de los campos de Meta.fields después de
        validarlos, así que cualquier valor escrito antes se perdería.

        Las relaciones de muchos a muchos exigen que el registro exista antes
        de poder asignarlas: no hay dónde apuntar hasta que el descuento tiene
        clave primaria. De ahí que se guarde primero y se asignen después.
        """
        descuento = super().save(commit=False)

        descuento.dia_inicio, descuento.mes_inicio = self.cleaned_data["fecha_inicio"]
        descuento.dia_fin, descuento.mes_fin = self.cleaned_data["fecha_fin"]

        if commit:
            descuento.save()
            # set() reemplaza la lista entera en lugar de agregar a la
            # existente, que es lo correcto tanto en el alta como en la edición.
            descuento.productos_empaquetados.set(self.empaquetados)
            descuento.productos_fraccionados.set(self.fraccionados)

        return descuento


class DescuentoPlazoEditarForm(forms.ModelForm):
    """
    Modificación de un descuento por plazo existente (RF-08).

    Permite cambiar el nombre, el porcentaje, las fechas y la lista de
    productos alcanzados.

    Las fechas y los productos llegan precargados con los valores actuales: sin
    eso, el usuario abriría el formulario en blanco y tendría que rearmar todo
    aunque solo quisiera corregir un porcentaje.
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
    # como "empaquetado-3,fraccionado-7,empaquetado-12".
    productos = forms.CharField(
        label="Productos",
        required=False,
        widget=forms.HiddenInput,
    )

    class Meta:
        model = DescuentoPlazo
        fields = ["nombre", "porcentaje"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
        }

    def __init__(self, *args, **kwargs):
        """
        Precarga las fechas y los productos actuales.

        El modelo guarda las fechas como cuatro enteros separados y los
        productos en dos relaciones distintas, así que hay que recomponer ambos
        al formato que espera el formulario.

        Solo se hace cuando el formulario no viene de un envío: si el usuario ya
        modificó algo, ese valor debe prevalecer sobre el guardado.
        """
        super().__init__(*args, **kwargs)

        if not self.instance.pk or self.is_bound:
            return

        self.fields["fecha_inicio"].initial = self.instance.desde_texto
        self.fields["fecha_fin"].initial = self.instance.hasta_texto

        # Los identificadores se arman con el mismo formato que produce el
        # buscador, para que el selector de la interfaz los entienda sin
        # necesidad de una traducción aparte.
        identificadores = [
            f"empaquetado-{producto.pk}" for producto in self.instance.productos_empaquetados.all()
        ] + [
            f"fraccionado-{producto.pk}" for producto in self.instance.productos_fraccionados.all()
        ]

        self.fields["productos"].initial = ",".join(identificadores)

    def clean_nombre(self):
        """Recorta espacios sobrantes de los extremos."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje(self):
        """
        Verifica que el porcentaje tenga sentido comercial.

        Cero no descontaría nada y cien regalaría el producto: ninguno de los
        dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje"]

        if porcentaje < 1:
            raise ValidationError("El descuento debe ser de al menos 1%.")

        if porcentaje > 99:
            raise ValidationError(
                "El descuento no puede llegar al 100%: el producto quedaría gratis."
            )

        return porcentaje

    def clean_fecha_inicio(self):
        """Valida el formato y devuelve la tupla (día, mes)."""
        return parsear_dia_mes(self.cleaned_data["fecha_inicio"], "inicio")

    def clean_fecha_fin(self):
        """Valida el formato y devuelve la tupla (día, mes)."""
        return parsear_dia_mes(self.cleaned_data["fecha_fin"], "finalización")

    def clean_productos(self):
        """
        Traduce los identificadores del selector a instancias reales.

        Es idéntica a la del formulario de alta. Se repite en lugar de heredar
        porque los dos formularios tienen ciclos de vida distintos —uno crea y
        el otro modifica— y encadenarlos por herencia haría que un cambio en el
        alta afectara a la edición sin que sea evidente.

        NO se rechaza una lista vacía: quitar todos los productos de un plazo es
        una operación válida, y equivale a dejarlo preparado sin alcance hasta
        que se le asignen otros.
        """
        crudo = self.cleaned_data.get("productos", "").strip()

        self.empaquetados = []
        self.fraccionados = []

        if not crudo:
            return crudo

        vistos = set()

        for identificador in crudo.split(","):
            identificador = identificador.strip()

            if not identificador or identificador in vistos:
                continue

            vistos.add(identificador)

            try:
                empaquetado, fraccionado = resolver_producto(identificador)
            except ValueError:
                raise ValidationError("Uno de los productos elegidos no es válido.")

            if empaquetado is not None:
                self.empaquetados.append(empaquetado)
            elif fraccionado is not None:
                self.fraccionados.append(fraccionado)
            else:
                raise ValidationError("Uno de los productos elegidos ya no está disponible.")

        return crudo

    def save(self, commit=True):
        """
        Guarda el descuento con sus fechas y productos actualizados.

        Las fechas se asignan acá y no en los clean_*: ModelForm reconstruye
        self.instance a partir de los campos de Meta.fields después de
        validarlos, así que cualquier valor escrito antes se perdería.

        set() reemplaza la lista entera en lugar de agregar a la existente. Es
        lo que corresponde en una edición: lo que el usuario ve en pantalla es
        la lista definitiva, así que un producto que quitó debe desaparecer y no
        quedar porque ya estaba.
        """
        descuento = super().save(commit=False)

        descuento.dia_inicio, descuento.mes_inicio = self.cleaned_data["fecha_inicio"]
        descuento.dia_fin, descuento.mes_fin = self.cleaned_data["fecha_fin"]

        if commit:
            descuento.save()
            descuento.productos_empaquetados.set(self.empaquetados)
            descuento.productos_fraccionados.set(self.fraccionados)

        return descuento


def buscar_productos_expirables(termino, limite=8):
    """
    Busca productos que pueden asociarse a un descuento por expiración.

    Deben cumplir tres condiciones:

      - Estar activos: uno dado de baja no debería recibir descuentos nuevos.
      - Tener fecha de vencimiento: sin ella no hay nada que anticipar.
      - No tener ya un descuento por expiración: dos descuentos sobre el mismo
        producto superpondrían sus ventanas de anticipación, y el sistema no
        tendría criterio para elegir cuál aplicar.

    Ese último filtro se hace acá y no solo al validar para que el producto ni
    siquiera aparezca en las sugerencias: descubrir que no se puede elegir
    recién al intentar guardarlo sería una pérdida de tiempo evitable.
    """
    if len(termino) < 2:
        return []

    filtro = models.Q(nombre__icontains=termino) | models.Q(codigo__icontains=termino)

    resultados = []

    for modelo, tipo in (
        (ProductoEmpaquetado, "empaquetado"),
        (ProductoFraccionado, "fraccionado"),
    ):
        consulta = (
            modelo.objects.filter(activo=True, es_expirable=True)
            .filter(filtro)
            .filter(descuentos_expiracion__isnull=True)
        )

        for producto in consulta[:limite]:
            resultados.append(
                {
                    "identificador": f"{tipo}-{producto.pk}",
                    "nombre": producto.nombre,
                    "codigo": producto.codigo,
                    "precio_venta": producto.precio_venta,
                    # El stock permite que el navegador impida cargar lotes por
                    # encima de lo que hay. Es una comodidad: la verificación
                    # real la hace el formulario del lado del servidor.
                    "stock": int(producto.cantidad_stock),
                    "tipo": tipo,
                }
            )

    # Se ordenan por nombre para que el listado combinado se lea de corrido, sin
    # que los empaquetados queden todos antes que los fraccionados.
    resultados.sort(key=lambda p: p["nombre"].lower())

    return resultados[:limite]


class DescuentoExpiracionForm(forms.ModelForm):
    """
    Alta de un descuento por expiración con sus lotes (RF-09).

    LOS LOTES VIAJAN COMO JSON

    Se cargan en el navegador antes de enviar el formulario, así que llegan
    como una lista serializada en un campo oculto. La alternativa —un formset
    de Django— exigiría que cada lote existiera como fila del formulario desde
    el inicio, y acá la cantidad la decide el usuario sobre la marcha.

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
        fields = ["nombre", "porcentaje", "dias_anticipacion"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
            "dias_anticipacion": {
                "required": "Ingrese los días de anticipación.",
                "invalid": "Los días deben ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta espacios sobrantes de los extremos."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje(self):
        """
        Verifica que el porcentaje tenga sentido comercial.

        Cero no descontaría nada y cien regalaría el producto: ninguno de los
        dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje"]

        if porcentaje < 1:
            raise ValidationError("El descuento debe ser de al menos 1%.")

        if porcentaje > 99:
            raise ValidationError(
                "El descuento no puede llegar al 100%: el producto quedaría gratis."
            )

        return porcentaje

    def clean_dias_anticipacion(self):
        """
        Verifica que la ventana de anticipación sea razonable.

        Menos de un día no daría margen para vender nada. Más de un año
        significaría que el descuento rige prácticamente siempre, lo que
        equivale a una rebaja permanente y correspondería a un descuento
        normal.
        """
        dias = self.cleaned_data["dias_anticipacion"]

        if dias < 1:
            raise ValidationError("La anticipación debe ser de al menos un día.")

        if dias > 365:
            raise ValidationError(
                "La anticipación no puede superar el año: para una rebaja "
                "permanente conviene un descuento normal."
            )

        return dias

    def clean_producto(self):
        """
        Traduce el identificador del buscador a una instancia real.

        Verifica además las dos condiciones que el buscador ya filtra: que el
        producto expire y que no tenga otro descuento por expiración. Se repiten
        acá porque el identificador viaja en un campo oculto y puede alterarse
        antes de enviarse.
        """
        identificador = self.cleaned_data["producto"]

        try:
            empaquetado, fraccionado = resolver_producto(identificador)
        except ValueError:
            raise ValidationError("El producto seleccionado no es válido.")

        producto = empaquetado or fraccionado

        if producto is None:
            raise ValidationError("El producto seleccionado ya no está disponible.")

        if not producto.es_expirable:
            raise ValidationError("El producto elegido no tiene fecha de vencimiento.")

        if producto.descuentos_expiracion.exclude(pk=self.instance.pk).exists():
            raise ValidationError(
                "Ese producto ya tiene un descuento por expiración. "
                "Elimine el existente antes de crear uno nuevo."
            )

        self.instance.producto_empaquetado = empaquetado
        self.instance.producto_fraccionado = fraccionado

        return identificador

    def clean_lotes(self):
        """
        Traduce el JSON de lotes a una lista de diccionarios validados.

        NO se rechaza una lista vacía: un descuento sin lotes es válido y
        permite dejarlo preparado antes de recibir la mercadería. Lo que no
        puede es aplicarse, y de eso se encarga la propiedad activo del modelo.

        Cada lote se valida por separado: la fecha debe existir y estar en el
        futuro, y la cantidad debe ser positiva.

        Un lote que vence hoy se rechaza igual que uno vencido: el descuento
        existe para dar margen de venta antes del vencimiento, y ese margen ya
        se agotó.
        """
        crudo = self.cleaned_data.get("lotes", "").strip()

        self.lotes_validados = []

        if not crudo:
            return crudo

        try:
            datos = json.loads(crudo)
        except json.JSONDecodeError:
            raise ValidationError("Los lotes cargados no tienen un formato válido.")

        if not isinstance(datos, list):
            raise ValidationError("Los lotes cargados no tienen un formato válido.")

        hoy = date.today()
        fechas_vistas = set()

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

            self.lotes_validados.append({"fecha": fecha, "cantidad": cantidad})

        return crudo

    def save(self, commit=True):
        """
        Guarda el descuento y sus lotes.

        Los lotes son registros aparte con una clave foránea al descuento, así
        que este debe existir antes de poder crearlos: no hay dónde apuntar
        hasta que tiene clave primaria.

        bulk_create inserta todos los lotes en una sola consulta en lugar de una
        por lote. Con tres o cuatro la diferencia es menor, pero es la forma
        correcta y no cuesta más escribirla.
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
        Verifica que los lotes no superen el stock real del producto.

        Cada lote representa mercadería física que está en el almacén, así que
        la suma de todos no puede exceder lo que hay. Sin este límite, el
        sistema podría afirmar que hay cuarenta unidades por vencer cuando en el
        estante quedan treinta.

        La comprobación va acá y no en clean_lotes porque necesita el producto,
        que se limpia en otro método: los clean_* corren en el orden en que los
        campos fueron declarados, y este método corre después de todos ellos.
        """
        datos = super().clean()

        producto = self.instance.producto

        # Sin producto no hay stock contra el cual comparar. El error de campo
        # obligatorio ya está reportado.
        if producto is None:
            return datos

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
    Modificación de un descuento por expiración existente (RF-09).

    Solo permite cambiar el nombre, el porcentaje y los días de anticipación.

    El producto asociado no se edita: cambiarlo equivaldría a crear un
    descuento distinto, y dejaría los lotes cargados apuntando a mercadería que
    ya no les corresponde. Quien necesite moverlo debe eliminar este y crear uno
    nuevo, que es una secuencia más explícita sobre lo que ocurre.

    Los lotes tampoco: se gestionan desde su propia pantalla, porque agregarlos
    y quitarlos es una operación de otra naturaleza.
    """

    class Meta:
        model = DescuentoExpiracion
        fields = ["nombre", "porcentaje", "dias_anticipacion"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del descuento."},
            "porcentaje": {
                "required": "Ingrese el porcentaje de descuento.",
                "invalid": "El porcentaje debe ser un número entero.",
            },
            "dias_anticipacion": {
                "required": "Ingrese los días de anticipación.",
                "invalid": "Los días deben ser un número entero.",
            },
        }

    def clean_nombre(self):
        """Recorta espacios sobrantes de los extremos."""
        nombre = self.cleaned_data["nombre"].strip()

        if not nombre:
            raise ValidationError("Ingrese el nombre del descuento.")

        return nombre

    def clean_porcentaje(self):
        """
        Verifica que el porcentaje tenga sentido comercial.

        Cero no descontaría nada y cien regalaría el producto: ninguno de los
        dos extremos corresponde a una oferta real.
        """
        porcentaje = self.cleaned_data["porcentaje"]

        if porcentaje < 1:
            raise ValidationError("El descuento debe ser de al menos 1%.")

        if porcentaje > 99:
            raise ValidationError(
                "El descuento no puede llegar al 100%: el producto quedaría gratis."
            )

        return porcentaje

    def clean_dias_anticipacion(self):
        """
        Verifica que la ventana de anticipación sea razonable.

        Menos de un día no daría margen para vender nada. Más de un año
        significaría que el descuento rige prácticamente siempre, lo que
        equivale a una rebaja permanente y correspondería a un descuento
        normal.
        """
        dias = self.cleaned_data["dias_anticipacion"]

        if dias < 1:
            raise ValidationError("La anticipación debe ser de al menos un día.")

        if dias > 365:
            raise ValidationError(
                "La anticipación no puede superar el año: para una rebaja "
                "permanente conviene un descuento normal."
            )

        return dias


class LotesForm(forms.Form):
    """
    Gestión de los lotes de un descuento por expiración (RF-09).

    No es un ModelForm: no edita un registro sino una colección entera. Lo que
    el usuario deja en pantalla es la lista definitiva, así que el guardado
    reemplaza todos los lotes en lugar de modificarlos uno por uno.

    Ese enfoque —borrar y recrear— es más simple que rastrear cuáles se
    agregaron, cuáles se quitaron y cuáles siguen igual. La contrapartida es que
    los lotes cambian de clave primaria en cada guardado, algo que no importa
    porque nada externo los referencia.

    Los lotes llegan como JSON en un campo oculto, igual que en el alta.
    """

    lotes = forms.CharField(
        label="Lotes",
        required=False,
        widget=forms.HiddenInput,
    )

    def __init__(self, *args, descuento=None, **kwargs):
        """
        Recibe el descuento cuyos lotes se están editando.

        Se pasa por parámetro y no se toma de la petición dentro del formulario,
        para que el formulario no dependa del ciclo de request y pueda probarse
        de forma aislada.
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
        """
        Traduce el JSON a una lista de diccionarios validados.

        Se acepta una lista vacía: quitar todos los lotes es una operación
        válida y equivale a desactivar el descuento, ya que sin fechas de
        vencimiento no hay nada contra lo cual comparar.

        Cada lote se valida por separado: la fecha debe existir y estar en el
        futuro, y la cantidad debe ser positiva. Un lote que vence hoy se
        rechaza igual que uno vencido, porque el descuento existe para dar
        margen de venta y ese margen ya se agotó.
        """
        crudo = self.cleaned_data.get("lotes", "").strip()

        self.lotes_validados = []

        if not crudo:
            return crudo

        try:
            datos = json.loads(crudo)
        except json.JSONDecodeError:
            raise ValidationError("Los lotes cargados no tienen un formato válido.")

        if not isinstance(datos, list):
            raise ValidationError("Los lotes cargados no tienen un formato válido.")

        hoy = date.today()
        fechas_vistas = set()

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
            # cargada dos veces. Sumarlos en uno solo es más claro.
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

            self.lotes_validados.append({"fecha": fecha, "cantidad": cantidad})

        return crudo

    def clean(self):
        """
        Verifica que los lotes no superen el stock real del producto.

        Cada lote representa mercadería física del almacén, así que la suma de
        todos no puede exceder lo que hay. Sin este límite, el sistema podría
        afirmar que hay cuarenta unidades por vencer cuando en el estante
        quedan treinta.
        """
        datos = super().clean()

        if self.descuento is None:
            return datos

        producto = self.descuento.producto

        if producto is None:
            return datos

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
        Reemplaza los lotes del descuento por los cargados.

        Se borran todos y se crean de nuevo en lugar de calcular las
        diferencias. Rastrear cuáles se agregaron, cuáles se quitaron y cuáles
        cambiaron de cantidad sería más código para el mismo resultado, y la
        cantidad de lotes por descuento es siempre baja.

        Va dentro de una transacción para que no pueda quedar el descuento sin
        lotes si la creación falla después del borrado.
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
