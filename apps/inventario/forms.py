import re  # noqa
from decimal import Decimal

from django import forms  # noqa
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.ventas.servicios import unidades_en_cobro, unidades_reservadas

from .models import (
    Categoria,
    Modelo,
    Marca,
    Tamano,
    Producto,
    ProductoEmpaquetado,
    ProductoFraccionado,
    FormulaCalculo,
    PRECIO_VENTA_MAXIMO,
)  # noqa


class FormulaForm(forms.Form):
    """
    Formulario para modificar la fórmula de cálculo de los precios de venta.

    Trae los parámetros vigentes y valida que estén completos y sean números
    enteros, el IVA entre 1 y 99 y la ganancia de 1 o más; al aplicar, el
    modelo los vuelve a controlar.
    """

    iva = forms.IntegerField(
        min_value=1,
        max_value=99,
        error_messages={
            "required": "Todos los parámetros son obligatorios.",
            "invalid": "Los parámetros deben ser números enteros.",
            "min_value": "El IVA debe estar entre 1 y 99.",
            "max_value": "El IVA debe estar entre 1 y 99.",
        },
    )
    ganancia = forms.IntegerField(
        min_value=1,
        max_value=2147483647,
        error_messages={
            "required": "Todos los parámetros son obligatorios.",
            "invalid": "Los parámetros deben ser números enteros.",
            "min_value": "La ganancia debe ser mayor o igual a 1.",
            "max_value": "La ganancia no puede superar 2.147.483.647.",
        },
    )

    def __init__(self, *args, formula, **kwargs):
        """Si no se indican otros valores, el formulario muestra los parámetros vigentes."""
        kwargs.setdefault("initial", {"iva": formula.iva, "ganancia": formula.ganancia})
        super().__init__(*args, **kwargs)


class ConfirmacionContrasenaForm(forms.Form):
    """
    Le pide al usuario que vuelva a escribir su contraseña antes de
    confirmar una acción sensible, como modificar la fórmula de precios.
    """

    password = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput,
        error_messages={"required": "La contraseña es obligatoria."},
    )

    def __init__(self, *args, usuario=None, **kwargs):
        """
        Guarda qué usuario está haciendo la operación, para poder
        comprobar después que la contraseña que escribió es la suya.
        """

        self.usuario = usuario
        super().__init__(*args, **kwargs)

    def clean_password(self):
        """
        Comprueba que la contraseña ingresada sea realmente la del usuario.

        Para eso se usa check_password(), que compara lo escrito contra el
        hash guardado en la base; la contraseña original nunca se
        desencripta ni queda expuesta en ningún momento.
        """
        password = self.cleaned_data["password"]

        if self.usuario is None or not self.usuario.check_password(password):
            raise forms.ValidationError("La contraseña es incorrecta.")

        return password


class ClasificacionForm(forms.ModelForm):
    """
    Formulario base para dar de alta una clasificación de producto.

    Las cuatro clasificaciones —categoría, marca, modelo y tamaño—
    funcionan todas igual, así que en vez de repetir la misma lógica cuatro
    veces, cada una hereda de este formulario.

    El formulario solo recibe y convierte los datos. Las reglas del nombre
    (no vacío, hasta 30 caracteres, sin repetir entre las activas) las valida
    el modelo, para que estén escritas en un solo lugar.
    """

    class Meta:
        fields = ["nombre"]


class CategoriaForm(ClasificacionForm):
    """
    Formulario para dar de alta una categoría de producto.

    Además del nombre, permite elegir una categoría padre: si se elige, la
    nueva queda como su subcategoría; si no, es una categoría raíz.
    """

    class Meta(ClasificacionForm.Meta):
        model = Categoria
        fields = ["nombre", "padre"]
        labels = {"padre": "Categoría padre"}
        error_messages = {
            "nombre": {
                "required": "Ingrese el nombre de la categoría.",
                "max_length": "El nombre no puede superar los 30 caracteres.",
            },
            "padre": {"invalid_choice": "La categoría seleccionada no existe."},
        }

    def __init__(self, *args, **kwargs):
        """
        Solo se ofrecen como padre las categorías activas.

        Si de todos modos llega una que no está entre las opciones (por
        ejemplo, porque otro usuario la dio de baja mientras se completaba el
        formulario), Django la rechaza con el mensaje de "no existe".
        """
        super().__init__(*args, **kwargs)
        self.fields["padre"].queryset = Categoria.objects.filter(baja=False)
        # Sin padre, la nueva es una categoría raíz.
        self.fields["padre"].empty_label = "Ninguna (categoría raíz)"


class MarcaForm(ClasificacionForm):
    """Formulario para dar de alta una marca de producto."""

    class Meta(ClasificacionForm.Meta):
        model = Marca
        error_messages = {
            "nombre": {
                "required": "Ingrese el nombre de la marca.",
                "max_length": "El nombre no puede superar los 30 caracteres.",
            }
        }


class ModeloForm(ClasificacionForm):
    """Formulario para dar de alta un modelo de producto."""

    class Meta(ClasificacionForm.Meta):
        model = Modelo
        error_messages = {
            "nombre": {
                "required": "Ingrese el nombre del modelo.",
                "max_length": "El nombre no puede superar los 30 caracteres.",
            }
        }


class TamanoForm(ClasificacionForm):
    """Formulario para dar de alta un tamaño de producto."""

    class Meta(ClasificacionForm.Meta):
        model = Tamano
        error_messages = {
            "nombre": {
                "required": "Ingrese la denominación del tamaño.",
                "max_length": "La denominación no puede superar los 30 caracteres.",
            }
        }


class UmbralForm(forms.Form):
    """
    Formulario para modificar el umbral mínimo de un producto empaquetado (el
    fraccionado no tiene umbral).

    Trae el umbral vigente y valida que esté completo y sea un número entero
    mayor o igual a 0; al confirmar, el modelo lo vuelve a controlar al guardar.
    """

    umbral_minimo = forms.IntegerField(
        min_value=0,
        max_value=2147483647,
        error_messages={
            "required": "El umbral mínimo es obligatorio.",
            "invalid": "El umbral mínimo debe ser un número entero.",
            "min_value": "El umbral mínimo debe ser mayor o igual a 0.",
            "max_value": "El umbral mínimo no puede superar 2.147.483.647.",
        },
    )

    def __init__(self, *args, producto, **kwargs):
        """Si no se indica otro valor, el formulario muestra el umbral vigente."""
        kwargs.setdefault("initial", {"umbral_minimo": producto.umbral_minimo})
        super().__init__(*args, **kwargs)


class ProductoEmpaquetadoForm(forms.Form):
    """
    Formulario para modificar un producto empaquetado.

    Trae solo los datos que se pueden modificar, completos con la información
    actual del producto. Todos son obligatorios, y el formulario valida cada
    regla antes de pedir la confirmación; al confirmar, el modelo las vuelve a
    controlar al guardar.

    No incluye el precio de venta ni el estado de stock (los calcula el
    sistema) ni el umbral mínimo, que se modifica aparte.
    """

    nombre = forms.CharField(
        max_length=89,
        error_messages={
            "required": "Ingrese el nombre del producto.",
            "max_length": "El nombre no puede superar los 89 caracteres.",
        },
    )
    marca = forms.ModelChoiceField(
        queryset=Marca.objects.filter(baja=False),
        empty_label="Seleccionar...",
        error_messages={
            "required": "Seleccione la marca.",
            "invalid_choice": "La marca seleccionada no existe.",
        },
    )
    modelo = forms.ModelChoiceField(
        queryset=Modelo.objects.filter(baja=False),
        empty_label="Seleccionar...",
        error_messages={
            "required": "Seleccione el modelo.",
            "invalid_choice": "El modelo seleccionado no existe.",
        },
    )
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.filter(baja=False),
        empty_label="Seleccionar...",
        error_messages={
            "required": "Seleccione la categoría.",
            "invalid_choice": "La categoría seleccionada no existe.",
        },
    )
    tamano = forms.ModelChoiceField(
        queryset=Tamano.objects.filter(baja=False),
        empty_label="Seleccionar...",
        error_messages={
            "required": "Seleccione el tamaño.",
            "invalid_choice": "El tamaño seleccionado no existe.",
        },
    )
    precio_compra = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        error_messages={
            "required": "Ingrese el precio de compra.",
            "invalid": "El precio de compra debe ser un número.",
            "max_decimal_places": "El precio de compra admite hasta dos decimales.",
            "max_digits": "El precio de compra no puede superar 99.999.999,99.",
            "max_whole_digits": "El precio de compra no puede superar 99.999.999,99.",
        },
    )
    cant_reposicion = forms.IntegerField(
        min_value=1,
        max_value=100000,
        error_messages={
            "required": "Ingrese la cantidad de reposición.",
            "invalid": "La cantidad de reposición debe ser un número entero.",
            "min_value": "La cantidad de reposición debe ser mayor a cero.",
            "max_value": "La cantidad de reposición no puede superar 100.000.",
        },
    )

    def __init__(self, *args, producto, **kwargs):
        """Si no se indican otros valores, el formulario muestra los datos actuales."""
        kwargs.setdefault(
            "initial",
            {
                "nombre": producto.nombre,
                "marca": producto.marca_id,
                "modelo": producto.modelo_id,
                "categoria": producto.categoria_id,
                "tamano": producto.tamano_id,
                "precio_compra": producto.precio_compra,
                "cant_reposicion": producto.cant_reposicion,
            },
        )
        super().__init__(*args, **kwargs)

    def clean_precio_compra(self):
        """
        Al modificar, el precio de compra puede ser 0 (y entonces el de venta
        también lo es), pero no negativo. El precio de venta que resulta de la
        fórmula vigente no puede superar el máximo que admite el sistema.
        """
        precio = self.cleaned_data["precio_compra"]
        if precio < 0:
            raise forms.ValidationError("El precio de compra no puede ser negativo.")
        if precio and FormulaCalculo.obtener_formula().aplicar(precio) > PRECIO_VENTA_MAXIMO:
            raise forms.ValidationError(
                "Con ese precio de compra, el precio de venta supera el máximo permitido."
            )
        return precio


class ProductoFraccionadoForm(forms.Form):
    """
    Formulario para modificar un producto fraccionado: solo el nombre,
    completo con su información actual. El resto de sus datos los hereda de
    su paquete de origen, y el stock lo cambian los procesos del sistema.
    """

    nombre = forms.CharField(
        max_length=100,
        error_messages={
            "required": "Ingrese el nombre del producto.",
            "max_length": "El nombre no puede superar los 100 caracteres.",
        },
    )

    def __init__(self, *args, producto, **kwargs):
        """Si no se indica otro valor, el formulario muestra el nombre actual."""
        kwargs.setdefault("initial", {"nombre": producto.nombre})
        super().__init__(*args, **kwargs)


class ProductoEmpaquetadoAltaForm(forms.Form):
    """
    Formulario de alta de un producto empaquetado y, si es fraccionable, de su
    fraccionado.

    Valida cada dato al presionar "Agregar", para que el usuario vea todos los
    errores antes de la confirmación: datos obligatorios, tipo y rango de cada
    uno, formato y unicidad de los códigos y el código del fraccionado. Al
    confirmar, el modelo vuelve a controlar las mismas reglas al registrar.

    Los nombres de los campos son los de ProductoEmpaquetado.crear(), así que
    los datos limpios se le pasan tal cual.
    """

    nombre = forms.CharField(
        max_length=89,
        error_messages={
            "required": "Ingrese el nombre del producto.",
            "max_length": "El nombre no puede superar los 89 caracteres.",
        },
    )
    cod_producto = forms.CharField(
        max_length=20,
        error_messages={
            "required": "Ingrese el código del producto.",
            "max_length": "El código no puede superar los 20 caracteres.",
        },
    )
    marca = forms.ModelChoiceField(
        queryset=Marca.objects.filter(baja=False),
        empty_label="Seleccionar...",
        error_messages={
            "required": "Seleccione la marca.",
            "invalid_choice": "La marca seleccionada no existe.",
        },
    )
    modelo = forms.ModelChoiceField(
        queryset=Modelo.objects.filter(baja=False),
        empty_label="Seleccionar...",
        error_messages={
            "required": "Seleccione el modelo.",
            "invalid_choice": "El modelo seleccionado no existe.",
        },
    )
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.filter(baja=False),
        empty_label="Seleccionar...",
        error_messages={
            "required": "Seleccione la categoría.",
            "invalid_choice": "La categoría seleccionada no existe.",
        },
    )
    tamano = forms.ModelChoiceField(
        queryset=Tamano.objects.filter(baja=False),
        empty_label="Seleccionar...",
        error_messages={
            "required": "Seleccione el tamaño.",
            "invalid_choice": "El tamaño seleccionado no existe.",
        },
    )
    tipo_medicion = forms.ChoiceField(
        choices=ProductoEmpaquetado.TipoMedicion.choices,
        error_messages={
            "required": "Seleccione el tipo de medición.",
            "invalid_choice": "El tipo de medición no es válido.",
        },
    )
    # Contenido por paquete: mayor a cero, con hasta dos decimales si se mide
    # por peso (que sea entero si se mide por unidades se revisa en clean()).
    cant_paquete = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        error_messages={
            "required": "Ingrese el contenido por paquete.",
            "invalid": "El contenido por paquete debe ser un número.",
            "max_decimal_places": "El contenido por paquete admite hasta dos decimales.",
            "max_digits": "El contenido por paquete no puede superar 99.999.999,99.",
            "max_whole_digits": "El contenido por paquete no puede superar 99.999.999,99.",
        },
    )
    es_fraccionable = forms.BooleanField(required=False)
    es_expirable = forms.BooleanField(required=False)

    # Datos opcionales: si quedan vacíos, el modelo les da su valor por defecto.
    precio_compra = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        error_messages={
            "invalid": "El precio de compra debe ser un número.",
            "max_decimal_places": "El precio de compra admite hasta dos decimales.",
            "max_digits": "El precio de compra no puede superar 99.999.999,99.",
            "max_whole_digits": "El precio de compra no puede superar 99.999.999,99.",
        },
    )
    cant_stock = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=99999999,
        error_messages={
            "invalid": "El stock debe ser un número entero.",
            "min_value": "El stock no puede ser negativo.",
            "max_value": "El stock no puede superar 99.999.999.",
        },
    )
    umbral_minimo = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=2147483647,
        error_messages={
            "invalid": "El umbral mínimo debe ser un número entero.",
            "min_value": "El umbral mínimo no puede ser negativo.",
            "max_value": "El umbral mínimo no puede superar 2.147.483.647.",
        },
    )
    cant_reposicion = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=100000,
        error_messages={
            "invalid": "La cantidad de reposición debe ser un número entero.",
            "min_value": "La cantidad de reposición debe ser mayor a cero.",
            "max_value": "La cantidad de reposición no puede superar 100.000.",
        },
    )

    # Código del producto fraccionado que se crea junto con el paquete. Solo
    # corresponde si el paquete es fraccionable.
    cod_fraccionable = forms.CharField(
        required=False,
        max_length=20,
        error_messages={"max_length": "El código no puede superar los 20 caracteres."},
    )

    def clean_cod_producto(self):
        """
        El usuario puede escribir el código en minúsculas: se guarda en
        mayúsculas. Solo admite letras y números, y no puede tenerlo otro
        producto (empaquetado o fraccionado): en ese caso el error nombra a ese
        producto y su modelo, para que el usuario sepa con cuál choca.
        """
        codigo = self.cleaned_data["cod_producto"].strip().upper()
        if not re.fullmatch(r"[A-Z0-9]+", codigo):
            raise forms.ValidationError(
                "El código solo puede tener letras y números, sin espacios."
            )
        existente = Producto.objects.select_related("modelo").filter(cod_producto=codigo).first()
        if existente:
            raise forms.ValidationError(
                f'El código ya lo tiene el producto "{existente.nombre}" '
                f"(modelo {existente.modelo})."
            )
        return codigo

    def clean_cod_fraccionable(self):
        """
        Ídem para el código del fraccionado: mayúsculas, solo letras y números,
        y que no lo tenga otro producto. Vacío equivale a no cargarlo.
        """
        codigo = self.cleaned_data["cod_fraccionable"].strip().upper()
        if not codigo:
            return None
        if not re.fullmatch(r"[A-Z0-9]+", codigo):
            raise forms.ValidationError(
                "El código solo puede tener letras y números, sin espacios."
            )
        if Producto.objects.filter(cod_producto=codigo).exists():
            raise forms.ValidationError("Ya existe un producto con ese código.")
        return codigo

    def clean_cant_paquete(self):
        contenido = self.cleaned_data["cant_paquete"]
        if contenido <= 0:
            raise forms.ValidationError("El contenido por paquete debe ser mayor a cero.")
        return contenido

    def clean_precio_compra(self):
        """Es opcional, pero si se carga tiene que ser mayor a cero."""
        precio = self.cleaned_data["precio_compra"]
        if precio is not None and precio <= 0:
            raise forms.ValidationError("El precio de compra debe ser mayor a cero.")
        return precio

    def clean(self):
        """
        Reglas que dependen de más de un dato:

          - si se mide por unidades, el contenido por paquete es un número
            entero;
          - si el producto es fraccionable, el código del fraccionado es
            obligatorio y distinto del código del paquete; si no lo es, no
            corresponde cargarlo;
          - el precio de venta que resulta de la fórmula vigente no puede
            superar el máximo que admite el sistema.
        """
        datos = super().clean()

        contenido = datos.get("cant_paquete")
        if (
            datos.get("tipo_medicion") == ProductoEmpaquetado.TipoMedicion.UNIDADES
            and contenido is not None
            and contenido != contenido.to_integral_value()
        ):
            self.add_error(
                "cant_paquete", "Si se mide por unidades, el contenido debe ser un número entero."
            )

        codigo_fraccionado = datos.get("cod_fraccionable")
        if datos.get("es_fraccionable"):
            if "cod_fraccionable" in datos and not codigo_fraccionado:
                self.add_error("cod_fraccionable", "Ingrese el código del producto fraccionado.")
            elif codigo_fraccionado and codigo_fraccionado == datos.get("cod_producto"):
                self.add_error(
                    "cod_fraccionable",
                    "El código del fraccionado debe ser distinto del código del producto.",
                )
        elif codigo_fraccionado:
            self.add_error(
                "cod_fraccionable",
                "Solo se carga un código de fraccionado si el producto es fraccionable.",
            )

        precio = datos.get("precio_compra")
        if precio and FormulaCalculo.obtener_formula().aplicar(precio) > PRECIO_VENTA_MAXIMO:
            self.add_error(
                "precio_compra",
                "Con ese precio de compra, el precio de venta supera el máximo permitido.",
            )
        return datos

    def agregar_errores(self, error):
        """
        Pasa al formulario los errores que informó el modelo al registrar, cada
        uno en su campo (los generales, arriba del formulario). Hace falta
        aunque el formulario ya validó todo: entre la validación y el registro,
        otro usuario pudo registrar el mismo código.
        """
        for campo, mensajes in error.message_dict.items():
            for mensaje in mensajes:
                self.add_error(campo if campo in self.fields else None, mensaje)


class FraccionarForm(forms.Form):
    """
    Formulario para fraccionar paquetes de un producto empaquetado.

    Pide la cantidad de paquetes a fraccionar y valida que sea un número entero
    de al menos 1 y que no supere los paquetes disponibles; al fraccionar, el
    modelo lo vuelve a controlar.

    Los paquetes disponibles son los que están en stock menos los que aparta
    alguna reserva pendiente. Se calculan al crearse el formulario
    (`disponibles` y `en_reserva`) y la ventana los muestra.
    """

    cantidad_a_fraccionar = forms.IntegerField(
        min_value=1,
        error_messages={
            "required": "La cantidad a fraccionar es obligatoria.",
            "invalid": "Debe fraccionar una cantidad entera de al menos un paquete.",
            "min_value": "Debe fraccionar una cantidad entera de al menos un paquete.",
        },
    )

    def __init__(self, *args, paquete, **kwargs):
        """
        Guarda el paquete de origen y calcula sus paquetes reservados, los que
        están en un cobro pendiente y los disponibles para fraccionar.
        """
        from apps.ventas.models import ItemOrdenPago, OrdenPago

        self.paquete = paquete
        self.en_reserva = int(unidades_reservadas(paquete))
        self.en_cobro = int(unidades_en_cobro(paquete))
        self.disponibles = int(paquete.cant_stock) - self.en_reserva - self.en_cobro
        ordenes = (
            ItemOrdenPago.objects.filter(producto=paquete, orden__estado=OrdenPago.Estado.PENDIENTE)
            .values("orden")
            .distinct()
            .count()
        )
        cobro = "en un cobro pendiente" if ordenes == 1 else "en cobros pendientes"
        # Lo apartado, como se lee entre paréntesis: "2 en reserva y 1 en un
        # cobro pendiente"; vacío si no hay nada apartado.
        apartado = []
        if self.en_reserva:
            apartado.append(f"{self.en_reserva} en reserva")
        if self.en_cobro:
            apartado.append(f"{self.en_cobro} {cobro}")
        self.apartado = " y ".join(apartado)
        super().__init__(*args, **kwargs)

    def clean_cantidad_a_fraccionar(self):
        """
        La cantidad no puede superar los paquetes disponibles; el error los
        informa, y también los reservados y los que están en un cobro pendiente
        si los hay.
        """
        cantidad = self.cleaned_data["cantidad_a_fraccionar"]
        disponibles = self.disponibles
        if cantidad > disponibles:
            paqt_disp = (
                "Hay 1 paquete disponible"
                if disponibles == 1
                else f"Hay {disponibles} paquetes disponibles"
            )
            if self.en_reserva and self.en_cobro:
                paqt_disp += f", {self.apartado}"
            elif self.apartado:
                paqt_disp += f" y {self.apartado}"
            raise forms.ValidationError(
                f"La cantidad a fraccionar supera el stock disponible. ({paqt_disp})."
            )
        return cantidad


class FiltroInventarioForm(forms.Form):
    """
    Los filtros de la lista del inventario. Llegan en la dirección y pueden
    escribirse a mano, así que ningún valor da error:

      - un tipo o un estado desconocidos se usan igual: no encuentran ningún
        producto;
      - un campo de búsqueda desconocido busca por nombre;
      - la búsqueda se toma sin los espacios de los extremos;
      - una marca, un modelo o un tamaño que no es un número, que no existe o
        que está dado de baja se ignora, como "Todas";
      - en la cascada de categorías, cada nivel solo se toma si es una
        categoría activa hija del nivel anterior. Así, al cambiar la
        categoría, la subcategoría que el navegador todavía envía (la de la
        categoría anterior) se descarta.
    """

    tipo = forms.CharField(required=False)
    marca = forms.CharField(required=False)
    modelo = forms.CharField(required=False)
    tamano = forms.CharField(required=False)
    estado = forms.CharField(required=False)
    q = forms.CharField(required=False)
    campo = forms.CharField(required=False)
    categoria = forms.CharField(required=False)
    subcategoria = forms.CharField(required=False)
    subcategoria_2 = forms.CharField(required=False)

    def clean_campo(self):
        return "codigo" if self.cleaned_data["campo"] == "codigo" else "nombre"

    def clean(self):
        """
        Marca, modelo y tamaño quedan como su id si son de una clasificación
        activa, o vacíos. Las categorías quedan como la categoría elegida en
        cada nivel, o None.
        """
        datos = super().clean()

        for campo, clase in [("marca", Marca), ("modelo", Modelo), ("tamano", Tamano)]:
            valor = datos.get(campo, "")
            if not (valor.isdigit() and clase.objects.filter(pk=valor, baja=False).exists()):
                datos[campo] = ""

        padre = None
        for nivel in ("categoria", "subcategoria", "subcategoria_2"):
            valor = datos.get(nivel, "")
            elegida = None
            if valor.isdigit() and (nivel == "categoria" or padre):
                elegida = Categoria.objects.filter(pk=valor, padre=padre, baja=False).first()
            datos[nivel] = elegida
            padre = elegida
        return datos

    def filtros(self):
        """Los filtros validados; el que no se pudo validar, con su valor por defecto."""
        self.is_valid()
        return {"tipo": "", "estado": "", "q": "", "campo": "nombre", **self.cleaned_data}


class PrecioEnMasaForm(forms.Form):
    """
    La ventana de la modificación del precio de compra en masa: el ajuste, el
    porcentaje y los filtros que eligen los productos alcanzados.

    El porcentaje es un número entero: al aumentar, desde 1; al disminuir, de
    1 a 99. Cada filtro empieza en "---" (no elegido, vacío) y ofrece "Todos"
    (o "Todas") y sus valores activos; las subcategorías, solo las de la
    categoría elegida en el nivel anterior. Hace falta al menos un filtro
    distinto de "---", y que algún producto los cumpla.
    """

    ajuste = forms.ChoiceField(
        choices=[("aumentar", "Aumentar"), ("disminuir", "Disminuir")],
        error_messages={
            "required": "Elija si se aumenta o se disminuye el precio.",
            "invalid_choice": "Elija si se aumenta o se disminuye el precio.",
        },
    )
    porcentaje = forms.IntegerField(
        min_value=1,
        error_messages={
            "required": "El porcentaje es obligatorio.",
            "invalid": "El porcentaje debe ser un número entero.",
            "min_value": "El porcentaje debe ser mayor o igual a 1.",
        },
    )
    categoria = forms.ChoiceField(label="Categoría", required=False)
    subcategoria = forms.ChoiceField(label="Subcategoría", required=False)
    subcategoria_2 = forms.ChoiceField(label="Subcategoría 2", required=False)
    marca = forms.ChoiceField(label="Marca", required=False)
    modelo = forms.ChoiceField(label="Modelo", required=False)
    tamano = forms.ChoiceField(label="Tamaño", required=False)

    def __init__(self, *args, **kwargs):
        """
        Arma las opciones de los filtros. Sin otro valor, "Aumentar" queda
        elegido. Cada nivel de categoría ofrece las subcategorías activas de la
        elegida en el nivel anterior; si no hay una elegida, solo "---".
        """
        kwargs["initial"] = {"ajuste": "aumentar", **kwargs.get("initial", {})}
        super().__init__(*args, **kwargs)

        for campo, clase, todos in [
            ("marca", Marca, "Todas"),
            ("modelo", Modelo, "Todos"),
            ("tamano", Tamano, "Todos"),
        ]:
            self.fields[campo].choices = [("", "---"), ("todos", todos)] + [
                (str(valor.pk), valor.nombre) for valor in clase.objects.filter(baja=False)
            ]

        opciones = list(Categoria.objects.filter(padre__isnull=True, baja=False))
        self.fields["categoria"].choices = [("", "---"), ("todos", "Todas")] + [
            (str(categoria.pk), categoria.nombre) for categoria in opciones
        ]
        for anterior, nivel in [("categoria", "subcategoria"), ("subcategoria", "subcategoria_2")]:
            elegido = str(self[anterior].value() or "")
            padre = next((c for c in opciones if str(c.pk) == elegido), None)
            opciones = list(padre.subcategorias_activas()) if padre else []
            self.fields[nivel].choices = [("", "---")] + [
                (str(categoria.pk), categoria.nombre) for categoria in opciones
            ]

    def clean(self):
        """
        Al disminuir, el porcentaje no puede llegar a 100 (el precio quedaría
        en 0). Con lo cargado válido, algún producto tiene que cumplir los
        filtros.
        """
        datos = super().clean()
        if datos.get("ajuste") == "disminuir" and (datos.get("porcentaje") or 0) > 99:
            self.add_error("porcentaje", "Al disminuir, el porcentaje debe estar entre 1 y 99.")
        if not self.errors and not self.productos().exists():
            raise ValidationError("Ningún producto cumple con los filtros elegidos.")
        return datos

    def productos(self):
        """
        Los productos alcanzados, en el orden de su clave: los empaquetados
        activos con precio de compra que cumplen los filtros elegidos. "---" no
        restringe y "Todos" tampoco, pero con todos en "---" no hay ninguno. La
        categoría más específica elegida incluye las que tiene debajo.
        """
        datos = self.cleaned_data
        filtros = ("categoria", "subcategoria", "subcategoria_2", "marca", "modelo", "tamano")
        if not any(datos.get(campo) for campo in filtros):
            return ProductoEmpaquetado.objects.none()

        consulta = ProductoEmpaquetado.objects.filter(baja=False, precio_compra__gt=0)
        for campo in ("marca", "modelo", "tamano"):
            if datos[campo] not in ("", "todos"):
                consulta = consulta.filter(**{f"{campo}_id": datos[campo]})

        elegida = next(
            (
                datos[nivel]
                for nivel in ("subcategoria_2", "subcategoria", "categoria")
                if datos[nivel] not in ("", "todos")
            ),
            None,
        )
        if elegida:
            # La elegida y sus subcategorías, hasta dos niveles por debajo.
            hijas = list(Categoria.objects.filter(padre_id=elegida).values_list("pk", flat=True))
            nietas = list(Categoria.objects.filter(padre_id__in=hijas).values_list("pk", flat=True))
            consulta = consulta.filter(categoria_id__in=[int(elegida), *hijas, *nietas])
        return consulta.order_by("pk")

    def fraccionados(self):
        """
        Los fraccionados de los productos alcanzados: están activos, porque un
        fraccionado solo se da de baja junto con su paquete.
        """
        return ProductoFraccionado.objects.filter(producto_origen__in=self.productos())

    def factor(self):
        """Por cuánto se multiplica el precio de compra: 1 más o menos el porcentaje."""
        variacion = Decimal(self.cleaned_data["porcentaje"]) / 100
        return 1 + variacion if self.cleaned_data["ajuste"] == "aumentar" else 1 - variacion


def datos_ocultos(form):
    """
    Los datos validados de un formulario de producto, como viajan ocultos
    hasta "Confirmar": la marca, el modelo, la categoría y el tamaño por su
    id; las casillas marcadas como las envía el navegador, y los números como
    texto, sin el formato del idioma. Las casillas sin marcar y los datos
    vacíos no viajan, igual que en el formulario.
    """
    datos = []
    for campo, valor in form.cleaned_data.items():
        if valor is None or valor is False or valor == "":
            continue
        if valor is True:
            valor = "on"
        elif hasattr(valor, "pk"):
            valor = valor.pk
        datos.append((campo, str(valor)))
    return datos


# ----------------------------------------------------------------------------
# Las ventanas de los lotes
# ----------------------------------------------------------------------------


def unidades_por_cargar(producto, lotes):
    """Las unidades del producto que la lista de lotes todavía no carga."""
    return producto.cant_stock - sum((lote["cantidad"] for lote in lotes), Decimal("0"))


class QuitarLoteForm(forms.Form):
    """
    El lote que se saca con "-" en la ventana de los lotes, por su
    identificador. Tiene que ser uno de la lista de la ventana: si no está (un
    pedido alterado, o la lista ya cambió en otra pestaña), no se saca nada.
    """

    quitar = forms.CharField()

    def __init__(self, *args, lotes, **kwargs):
        super().__init__(*args, **kwargs)
        self.lotes = lotes

    def clean_quitar(self):
        quitar = self.cleaned_data["quitar"]
        if quitar not in {lote["id"] for lote in self.lotes}:
            raise ValidationError("El lote no está en la lista.")
        return quitar


class CargaDeLotesForm(forms.Form):
    """
    Confirmar los lotes de la ventana: controla que la lista cargue todas las
    unidades del producto. No tiene campos: la lista está en la sesión del
    usuario, no la envía el navegador.
    """

    def __init__(self, *args, lotes, producto, **kwargs):
        super().__init__(*args, **kwargs)
        self.lotes = lotes
        self.producto = producto

    def clean(self):
        por_cargar = unidades_por_cargar(self.producto, self.lotes)
        if por_cargar > 0:
            raise ValidationError(f"Faltan cargar {por_cargar.normalize():f} unidades.")
        return super().clean()


class LoteForm(forms.Form):
    """
    El lote que se agrega con "+" en la ventana de los lotes: la cantidad y la
    fecha de vencimiento, que se elige en el calendario del navegador y llega
    como AAAA-MM-DD.

    Recibe el producto, para saber si admite decimales (un
    fraccionado por peso, hasta dos), y las unidades que faltan por cargar,
    que la cantidad no puede superar.
    """

    cantidad = forms.DecimalField(
        decimal_places=2,
        error_messages={
            "required": "Ingrese la cantidad del lote.",
            "invalid": "La cantidad debe ser un número.",
            "max_decimal_places": "La cantidad admite hasta dos decimales.",
        },
    )
    fecha = forms.DateField(
        input_formats=["%Y-%m-%d"],
        error_messages={
            "required": "Ingrese la fecha de vencimiento.",
            "invalid": "Elija una fecha válida.",
        },
    )

    def __init__(self, *args, producto, por_cargar, **kwargs):
        super().__init__(*args, **kwargs)
        self.producto = producto
        self.por_cargar = por_cargar

    def clean_cantidad(self):
        cantidad = self.cleaned_data["cantidad"]
        if cantidad <= 0:
            raise ValidationError("La cantidad debe ser mayor a 0.")
        if not self.producto.admite_stock_decimal() and cantidad != cantidad.to_integral_value():
            raise ValidationError("La cantidad debe ser un número entero.")
        if cantidad > self.por_cargar:
            faltan = self.por_cargar.normalize()
            raise ValidationError(
                f"La cantidad no puede superar las {faltan:f} unidades por cargar."
            )
        return cantidad

    def clean_fecha(self):
        # El calendario no ofrece días pasados, pero el pedido puede armarse a
        # mano: la fecha se vuelve a controlar acá.
        fecha = self.cleaned_data["fecha"]
        if fecha < timezone.localdate():
            raise ValidationError("La fecha de vencimiento no puede ser anterior a hoy.")
        return fecha
