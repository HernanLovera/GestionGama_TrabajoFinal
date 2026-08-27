"""
Formularios del módulo de Inventario — Gestión Gama.
"""

import re  # noqa
from django.db import transaction
from django import forms  # noqa
from .models import (
    CategoriaProducto,
    ProductoEmpaquetado,
    ProductoFraccionado,
    FormulaCalculo,
)  # noqa

PATRON_CATEGORIA = re.compile(r"^[A-Za-zÁÉÍÓÚáéíóúÑñÜü0-9 ]+$")


class FormulaForm(forms.ModelForm):
    """
    Formulario de modificación de la fórmula de cálculo (CU-09).

    Valida únicamente los porcentajes. La confirmación por contraseña se maneja
    aparte, en ConfirmacionForm: son dos pasos distintos del flujo y mezclarlos
    obligaría a arrastrar la contraseña por una pantalla donde todavía no hace
    falta.
    """

    class Meta:
        model = FormulaCalculo
        fields = ["iva", "ganancia"]
        error_messages = {
            "iva": {
                "required": "Ingrese el porcentaje de IVA.",
                "invalid": "El IVA debe ser un número.",
            },
            "ganancia": {
                "required": "Ingrese el porcentaje de ganancia.",
                "invalid": "La ganancia debe ser un número.",
            },
        }

    def clean_iva(self):
        """Rechaza porcentajes negativos: no existe un IVA por debajo de cero."""
        iva = self.cleaned_data["iva"]
        if iva < 0:
            raise forms.ValidationError("El IVA no puede ser negativo.")
        return iva

    def clean_ganancia(self):
        """
        Rechaza ganancias negativas.

        Una ganancia negativa haría que el sistema vendiera por debajo del costo
        en todo el inventario a la vez, que es exactamente el escenario que el
        R-07 del análisis de riesgos identifica como crítico.
        """
        ganancia = self.cleaned_data["ganancia"]
        if ganancia < 0:
            raise forms.ValidationError("La ganancia no puede ser negativa.")
        return ganancia


class ConfirmacionForm(forms.Form):
    """
    Confirmación por contraseña del usuario en sesión (CU-09).

    Se exige la contraseña porque modificar la fórmula desencadena una
    actualización masiva e irreversible de todos los precios del sistema. Es la
    misma precaución que el R-07 del análisis de riesgos plantea para evitar que
    un error de tipeo o un equipo desatendido alteren el inventario completo.
    """

    password = forms.CharField(
        label="Confirmar contraseña",
        widget=forms.PasswordInput,
        error_messages={"required": "Ingrese su contraseña para confirmar."},
    )

    def __init__(self, *args, usuario=None, **kwargs):
        """
        Recibe el usuario en sesión para poder verificar su contraseña.

        Se pasa por parámetro y no se toma de request dentro del formulario,
        para que el formulario no dependa del ciclo de petición y pueda
        probarse de forma aislada.
        """
        self.usuario = usuario
        super().__init__(*args, **kwargs)

    def clean_password(self):
        """
        Verifica la contraseña contra el hash almacenado del usuario.

        check_password() compara el valor ingresado con el hash guardado; nunca
        se descifra la contraseña original (RNF-11).
        """
        password = self.cleaned_data["password"]

        if self.usuario is None or not self.usuario.check_password(password):
            raise forms.ValidationError("La contraseña ingresada es incorrecta.")

        return password


class CategoriaForm(forms.ModelForm):
    """
    Alta de una categoría de producto.

    Valida que el nombre contenga solo letras, números y espacios: los símbolos
    no aportan nada a un nombre de categoría y complican después las búsquedas
    y los filtros del inventario.
    """

    class Meta:
        model = CategoriaProducto
        fields = ["nombre"]
        error_messages = {
            "nombre": {
                "required": "Ingrese el nombre de la categoría.",
                "unique": "Ya existe una categoría con ese nombre.",
                "max_length": "El nombre no puede superar los 60 caracteres.",
            }
        }

    def clean_nombre(self):
        """
        Normaliza y valida el nombre.

        Se recortan los espacios de los extremos y se colapsan los internos
        repetidos, de modo que "Pinturas  " y "Pinturas" no puedan coexistir
        como categorías distintas. La comprobación de unicidad del modelo se
        aplica sobre el valor ya normalizado.
        """
        nombre = self.cleaned_data["nombre"].strip()

        # Colapsa dos o más espacios seguidos en uno solo.
        nombre = re.sub(r"\s+", " ", nombre)

        if not nombre:
            raise forms.ValidationError("Ingrese el nombre de la categoría.")

        if not PATRON_CATEGORIA.match(nombre):
            raise forms.ValidationError("El nombre solo puede contener letras, números y espacios.")

        # La unicidad se verifica sin distinguir mayúsculas: "Pinturas" y
        # "pinturas" son la misma categoría para quien usa el sistema, aunque
        # para la base de datos sean cadenas distintas.
        if CategoriaProducto.objects.filter(nombre__iexact=nombre).exists():
            raise forms.ValidationError("Ya existe una categoría con ese nombre.")

        return nombre


class UmbralForm(forms.Form):
    """
    Modificación del umbral mínimo de un producto (RF-03).

    Es un Form y no un ModelForm porque debe servir para los dos modelos: el
    umbral es un entero en el empaquetado y un decimal en el fraccionado, ya
    que este último puede venderse por peso y quedar en 5,5 kg.

    Se acepta un decimal en ambos casos y la vista lo adapta al guardar: el
    campo del empaquetado descarta la parte fraccionaria por ser entero.
    """

    umbral_minimo = forms.IntegerField(
        label="Umbral mínimo",
        min_value=0,
        error_messages={
            "required": "Ingrese el umbral mínimo.",
            "invalid": "El umbral debe ser un número entero.",
            "min_value": "El umbral no puede ser negativo.",
        },
    )


class ProductoEmpaquetadoForm(forms.ModelForm):
    """
    Modificación de un producto empaquetado (CU-02).

    No incluye el precio de venta ni el estado de stock: los calcula el sistema
    al guardar, a partir del precio de compra y la fórmula vigente (CU-08).
    Ofrecerlos como campos editables invitaría a cargar valores que el propio
    save() sobreescribiría de inmediato.

    Tampoco incluye el umbral mínimo, que tiene su propio flujo desde el
    detalle de la fila.
    """

    class Meta:
        model = ProductoEmpaquetado
        fields = [
            "nombre",
            "marca",
            "modelo",
            "categoria",
            "tamano",
            "cantidad_stock",
            "precio_compra",
            "es_expirable",
        ]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del producto."},
            "cantidad_stock": {
                "required": "Ingrese la cantidad en stock.",
                "invalid": "El stock debe ser un número entero.",
            },
            "precio_compra": {"invalid": "El precio debe ser un número."},
        }

    def __init__(self, *args, **kwargs):
        """
        Ajusta el desplegable de categorías.

        empty_label define el texto de la opción vacía; sin esto, Django muestra
        un guion suelto que no explica qué significa.
        """
        super().__init__(*args, **kwargs)
        self.fields["categoria"].queryset = CategoriaProducto.objects.all()
        self.fields["categoria"].empty_label = "Seleccionar..."


class ProductoFraccionadoForm(forms.ModelForm):
    """
    Modificación de un producto fraccionado (CU-05).

    Solo permite editar el nombre y el stock. El resto de los atributos —marca,
    modelo, categoría, tamaño y medición— se heredan del paquete de origen y no
    pueden diferir: un tornillo suelto es el mismo producto que los de la caja.

    Tampoco se edita el precio: se deriva del precio del paquete dividido por su
    contenido (RF-02).
    """

    class Meta:
        model = ProductoFraccionado
        fields = ["nombre", "cantidad_stock"]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del producto."},
            "cantidad_stock": {
                "required": "Ingrese la cantidad en stock.",
                "invalid": "El stock debe ser un número.",
            },
        }

    def clean_cantidad_stock(self):
        """
        Exige un stock entero en los productos que se cuentan por unidad.

        La columna admite decimales porque los productos vendidos por peso
        pueden quedar en 30,5 kg tras una venta de medio kilo. Pero medio
        tornillo no existe: en los medidos por unidad, un valor fraccionario
        sería un error de carga y no un dato real.

        La medición se toma de la instancia y no del formulario porque no es un
        campo editable: se hereda del paquete de origen.
        """
        stock = self.cleaned_data["cantidad_stock"]

        es_por_peso = self.instance.medicion == ProductoFraccionado.Medicion.PESO

        # El resto de la división por uno es la parte decimal: si no es cero,
        # el valor tiene fracción.
        if not es_por_peso and stock % 1 != 0:
            raise forms.ValidationError(
                "Este producto se mide por unidades: el stock debe ser un " "número entero."
            )

        return stock


def _codigo_en_uso(codigo, excluir_pk=None):
    """
    Indica si un código ya pertenece a algún producto del sistema.

    Se consulta contra ambos modelos: los códigos identifican productos en el
    sistema entero, y un empaquetado no puede compartir código con un
    fraccionado. Al escanear un código de barras, el sistema debe encontrar un
    único producto.
    """
    empaquetados = ProductoEmpaquetado.objects.filter(codigo__iexact=codigo)
    fraccionados = ProductoFraccionado.objects.filter(codigo__iexact=codigo)

    if excluir_pk is not None:
        empaquetados = empaquetados.exclude(pk=excluir_pk)

    return empaquetados.exists() or fraccionados.exists()


class ProductoEmpaquetadoAltaForm(forms.ModelForm):
    """
    Alta de un producto empaquetado y, si corresponde, de su fraccionado
    derivado (CU-01, CU-04).

    A diferencia del formulario de edición, incluye los campos que definen la
    naturaleza del producto y no deberían cambiar después: el código, la forma
    de medición, el contenido del paquete y si es fraccionable.

    No incluye el precio de venta ni el estado de stock: los calcula el sistema
    al guardar, a partir del precio de compra y la fórmula vigente (CU-08).
    """

    # Campo que no pertenece al modelo: es el código del producto fraccionado
    # que se creará junto con este paquete.
    #
    # Se pide acá y no en una pantalla aparte porque los dos productos nacen
    # juntos: separarlos obligaría al usuario a completar dos formularios para
    # dar de alta lo que conceptualmente es una sola mercadería.
    codigo_fraccionado = forms.CharField(
        label="Código fraccionado",
        max_length=30,
        required=False,
        error_messages={"max_length": "El código no puede superar los 30 caracteres."},
    )

    # Campos que el modelo permite vacíos pero que en el alta son obligatorios.
    #
    # La diferencia es deliberada: el modelo los deja opcionales porque un
    # producto cargado desde un catálogo de proveedor (CU-11) puede llegar
    # incompleto, pero una carga manual debe estar completa desde el inicio.
    OBLIGATORIOS = (
        "marca",
        "modelo",
        "categoria",
        "tamano",
        "precio_compra",
        "medicion",
    )

    class Meta:
        model = ProductoEmpaquetado
        fields = [
            "nombre",
            "codigo",
            "marca",
            "modelo",
            "categoria",
            "tamano",
            "cantidad_stock",
            "precio_compra",
            "medicion",
            "cantidad_por_paquete",
            "es_fraccionable",
            "es_expirable",
            "umbral_minimo",
        ]
        error_messages = {
            "nombre": {"required": "Ingrese el nombre del producto."},
            "codigo": {
                "required": "Ingrese el código del producto.",
                "unique": "Ya existe un producto con ese código.",
            },
            "cantidad_stock": {
                "required": "Ingrese la cantidad en stock.",
                "invalid": "El stock debe ser un número entero.",
            },
            "cantidad_por_paquete": {
                "required": "Ingrese el contenido del paquete.",
                "invalid": "El contenido debe ser un número.",
            },
            "umbral_minimo": {
                "required": "Ingrese el umbral mínimo.",
                "invalid": "El umbral debe ser un número entero.",
            },
        }

    def __init__(self, *args, **kwargs):
        """Ajusta el desplegable de categorías y marca los campos obligatorios."""
        super().__init__(*args, **kwargs)

        self.fields["categoria"].queryset = CategoriaProducto.objects.all()
        self.fields["categoria"].empty_label = "Seleccionar..."

        for campo in self.OBLIGATORIOS:
            self.fields[campo].required = True

    def clean_codigo(self):
        """Normaliza el código del paquete y verifica que no esté en uso."""
        codigo = self.cleaned_data["codigo"].strip().upper()

        if _codigo_en_uso(codigo):
            raise forms.ValidationError("Ya existe un producto con ese código.")

        return codigo

    def clean_codigo_fraccionado(self):
        """Normaliza el código del fraccionado, si se cargó."""
        codigo = self.cleaned_data.get("codigo_fraccionado", "").strip().upper()
        return codigo

    def clean(self):
        """
        Valida las reglas que dependen de más de un campo.

        Son tres:

          1. Un paquete fraccionable debe contener más de una unidad. Con
             contenido uno, abrirlo daría una sola unidad —el paquete mismo— y
             el precio unitario coincidiría con el del paquete entero.

          2. Si es fraccionable, el código del fraccionado es obligatorio: es el
             que se va a escanear al vender unidades sueltas.

          3. Ese código no puede repetir el del paquete ni el de ningún otro
             producto. Se comprueba acá y no en clean_codigo_fraccionado porque
             necesita comparar contra el código del paquete, que se limpia en
             otro método.
        """
        datos = super().clean()

        es_fraccionable = datos.get("es_fraccionable")
        contenido = datos.get("cantidad_por_paquete")
        codigo_paquete = datos.get("codigo")
        codigo_frac = datos.get("codigo_fraccionado")

        if es_fraccionable and contenido is not None and contenido <= 1:
            self.add_error(
                "cantidad_por_paquete",
                "Un paquete fraccionable debe contener más de una unidad.",
            )

        if es_fraccionable:
            if not codigo_frac:
                self.add_error(
                    "codigo_fraccionado",
                    "Ingrese el código del producto fraccionado.",
                )
            elif codigo_frac == codigo_paquete:
                self.add_error(
                    "codigo_fraccionado",
                    "El código del fraccionado debe ser distinto al del paquete.",
                )
            elif _codigo_en_uso(codigo_frac):
                self.add_error(
                    "codigo_fraccionado",
                    "Ya existe un producto con ese código.",
                )

        return datos

    @transaction.atomic
    def save(self, commit=True):
        """
        Guarda el paquete y, si es fraccionable, su producto derivado.

        La transacción atómica es lo que garantiza que no quede un paquete
        marcado como fraccionable sin su fraccionado correspondiente: si la
        creación del segundo fallara, tampoco se guarda el primero.

        Devuelve una tupla (paquete, fraccionado). El segundo es None cuando el
        paquete no es fraccionable.
        """
        paquete = super().save(commit=commit)

        fraccionado = None

        if commit and paquete.es_fraccionable:
            fraccionado = ProductoFraccionado.crear_desde_paquete(
                paquete,
                self.cleaned_data["codigo_fraccionado"],
            )

        return paquete, fraccionado


class FraccionarForm(forms.Form):
    """
    Cantidad de paquetes a abrir para generar unidades sueltas (CU-10).

    Se expresa en paquetes y no en unidades porque es lo que el usuario tiene
    delante: abre tres cajas, no "setenta y cinco tornillos". El sistema hace la
    conversión multiplicando por el contenido del paquete.
    """

    cantidad = forms.IntegerField(
        label="Cantidad",
        min_value=1,
        error_messages={
            "required": "Ingrese la cantidad de paquetes a fraccionar.",
            "invalid": "La cantidad debe ser un número entero.",
            "min_value": "Debe fraccionar al menos un paquete.",
        },
    )

    def __init__(self, *args, paquete=None, **kwargs):
        """
        Recibe el paquete de origen para poder validar contra su stock.

        Se pasa por parámetro y no se toma de la petición dentro del formulario,
        para que el formulario no dependa del ciclo de request y pueda probarse
        de forma aislada.
        """
        self.paquete = paquete
        super().__init__(*args, **kwargs)

    def clean_cantidad(self):
        """
        Verifica que haya paquetes suficientes para fraccionar.

        Sin esta comprobación, el stock del empaquetado quedaría en negativo:
        el sistema mostraría menos cero cajas en el almacén, un dato que no
        corresponde a ninguna realidad física y que además rompería el cálculo
        del estado de stock.

        La verificación se hace acá y no solo en el navegador porque el máximo
        del campo puede alterarse antes de enviar, y porque entre que se abre el
        modal y se confirma, otro usuario pudo haber vendido parte del stock.
        """
        cantidad = self.cleaned_data["cantidad"]

        if self.paquete is None:
            return cantidad

        disponible = self.paquete.cantidad_stock

        if cantidad > disponible:
            raise forms.ValidationError(
                f"Solo hay {disponible} paquete{'s' if disponible != 1 else ''} "
                f"en stock. No es posible fraccionar {cantidad}."
            )

        return cantidad

    @property
    def unidades_resultantes(self):
        """
        Unidades sueltas que se obtendrán al fraccionar.

        Es la cantidad de paquetes multiplicada por el contenido de cada uno:
        tres cajas de veinticinco tornillos dan setenta y cinco unidades.

        Solo tiene sentido llamarla después de validar, cuando cleaned_data ya
        existe.
        """
        return self.cleaned_data["cantidad"] * self.paquete.cantidad_por_paquete

    @property
    def stock_restante(self):
        """Paquetes cerrados que quedarán tras el fraccionamiento."""
        return self.paquete.cantidad_stock - self.cleaned_data["cantidad"]
