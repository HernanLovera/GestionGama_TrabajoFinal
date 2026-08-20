"""
Formularios del módulo de Inventario — Gestión Gama.
"""

import re  # noqa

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

    umbral_minimo = forms.DecimalField(
        label="Umbral mínimo",
        min_value=0,
        max_digits=12,
        decimal_places=3,
        error_messages={
            "required": "Ingrese el umbral mínimo.",
            "invalid": "El umbral debe ser un número.",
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
    Para cambiarlos hay que modificar el paquete, y el cambio se propaga solo.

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
