"""
Tests de los formularios del módulo de Inventario — Gestión Gama.

Verifican las validaciones que protegen la integridad de los datos antes de
llegar a la base: campos obligatorios, unicidad de códigos, coherencia entre
campos relacionados y límites de stock.
"""

from decimal import Decimal

import pytest

from apps.inventario.forms import (
    CategoriaForm,
    FraccionarForm,
    ProductoEmpaquetadoAltaForm,
    ProductoFraccionadoForm,
    UmbralForm,
)
from apps.inventario.models import ProductoEmpaquetado, ProductoFraccionado

pytestmark = pytest.mark.django_db


def datos_alta(categoria, **cambios):
    """
    Devuelve un conjunto de datos válido para el alta de un empaquetado.

    Los tests parten de este conjunto y alteran solo el campo que quieren
    probar. Así, cuando uno falla, la causa es inequívocamente ese campo y no
    algún otro que quedó mal cargado.
    """
    base = {
        "nombre": "Caja de tornillos 8x60 mm",
        "codigo": "FIJ-9001",
        "marca": "Bahco",
        "modelo": "B-860",
        "categoria": str(categoria.pk),
        "tamano": "8x60 mm",
        "cantidad_stock": "40",
        "precio_compra": "1200.00",
        "medicion": "unidades",
        "cantidad_por_paquete": "25",
        "umbral_minimo": "30",
    }
    base.update(cambios)
    return base


# ############################################################################
# ALTA DE PRODUCTO EMPAQUETADO (CU-01, CU-04)
# ############################################################################


class TestProductoEmpaquetadoAltaForm:
    def test_datos_completos_son_validos(self, formula, categoria):
        form = ProductoEmpaquetadoAltaForm(datos_alta(categoria))

        assert form.is_valid(), form.errors

    @pytest.mark.parametrize(
        "campo",
        [
            "nombre",
            "codigo",
            "marca",
            "modelo",
            "categoria",
            "tamano",
            "precio_compra",
            "medicion",
            "cantidad_por_paquete",
        ],
    )
    def test_campos_obligatorios(self, formula, categoria, campo):
        """
        Una carga manual debe estar completa desde el inicio.

        El modelo deja varios de estos campos opcionales porque un producto
        importado de un catálogo de proveedor puede llegar incompleto, pero el
        formulario de alta los exige.
        """
        # El campo se vacía sobre el diccionario ya armado y no pasándolo como
        # argumento: cuando el campo bajo prueba es "categoria", pasarlo por
        # nombre chocaría con el parámetro homónimo de datos_alta().
        datos = datos_alta(categoria)
        datos[campo] = ""

        form = ProductoEmpaquetadoAltaForm(datos)

        assert not form.is_valid()
        assert campo in form.errors

    def test_codigo_duplicado_es_rechazado(self, formula, categoria, paquete):
        form = ProductoEmpaquetadoAltaForm(datos_alta(categoria, codigo=paquete.codigo))

        assert not form.is_valid()
        assert "codigo" in form.errors

    def test_codigo_duplicado_ignora_mayusculas(self, formula, categoria, paquete):
        """
        "fij-0001" y "FIJ-0001" son el mismo código.

        Sin esta comprobación, dos productos distintos responderían al mismo
        código escaneado.
        """
        form = ProductoEmpaquetadoAltaForm(datos_alta(categoria, codigo=paquete.codigo.lower()))

        assert not form.is_valid()
        assert "codigo" in form.errors

    def test_codigo_no_puede_chocar_con_un_fraccionado(self, formula, categoria, fraccionado):
        """
        Los códigos son únicos en todo el sistema, no por tipo de producto.

        Al escanear un código, el sistema debe encontrar exactamente uno.
        """
        form = ProductoEmpaquetadoAltaForm(datos_alta(categoria, codigo=fraccionado.codigo))

        assert not form.is_valid()
        assert "codigo" in form.errors

    def test_codigo_se_normaliza_a_mayusculas(self, formula, categoria):
        form = ProductoEmpaquetadoAltaForm(datos_alta(categoria, codigo="fij-9001"))

        assert form.is_valid(), form.errors
        assert form.cleaned_data["codigo"] == "FIJ-9001"

    def test_fraccionable_exige_codigo_del_fraccionado(self, formula, categoria):
        """
        Sin código, el fraccionado no puede escanearse al vender.

        Marcar la casilla sin completarlo dejaría un producto inaccesible desde
        el mostrador.
        """
        form = ProductoEmpaquetadoAltaForm(
            datos_alta(categoria, es_fraccionable="on", cantidad_por_paquete="25")
        )

        assert not form.is_valid()
        assert "codigo_fraccionado" in form.errors

    def test_fraccionable_exige_contenido_mayor_a_uno(self, formula, categoria):
        """
        Un paquete de una unidad no puede fraccionarse.

        Abrirlo daría una sola unidad —el paquete mismo— y su precio unitario
        coincidiría con el del paquete entero.
        """
        form = ProductoEmpaquetadoAltaForm(
            datos_alta(
                categoria,
                es_fraccionable="on",
                cantidad_por_paquete="1",
                codigo_fraccionado="FIJ-9001-F",
            )
        )

        assert not form.is_valid()
        assert "cantidad_por_paquete" in form.errors

    def test_el_codigo_del_fraccionado_no_puede_igualar_al_del_paquete(self, formula, categoria):
        form = ProductoEmpaquetadoAltaForm(
            datos_alta(
                categoria,
                es_fraccionable="on",
                codigo_fraccionado="FIJ-9001",
            )
        )

        assert not form.is_valid()
        assert "codigo_fraccionado" in form.errors

    def test_el_codigo_del_fraccionado_no_puede_estar_en_uso(self, formula, categoria, paquete):
        form = ProductoEmpaquetadoAltaForm(
            datos_alta(
                categoria,
                es_fraccionable="on",
                codigo_fraccionado=paquete.codigo,
            )
        )

        assert not form.is_valid()
        assert "codigo_fraccionado" in form.errors

    def test_no_fraccionable_ignora_el_codigo_del_fraccionado(self, formula, categoria):
        """
        Sin la casilla marcada, el código sobrante no debe bloquear el alta: es
        un residuo de haber marcado y desmarcado la opción.
        """
        form = ProductoEmpaquetadoAltaForm(datos_alta(categoria, codigo_fraccionado="SOBRANTE-01"))

        assert form.is_valid(), form.errors

    def test_guardar_no_fraccionable_crea_un_solo_producto(self, formula, categoria):
        form = ProductoEmpaquetadoAltaForm(datos_alta(categoria))
        assert form.is_valid(), form.errors

        paquete, fraccionado = form.save()

        assert fraccionado is None
        assert ProductoFraccionado.objects.count() == 0
        assert paquete.precio_venta == Decimal("2688.00")  # 1200 x 2,24

    def test_guardar_fraccionable_crea_los_dos_productos(self, formula, categoria):
        """
        El fraccionado nace junto con su paquete.

        Es lo que reemplazó al alta por separado: al eliminarla, el paquete
        nunca puede quedar marcado como fraccionable sin su derivado.
        """
        form = ProductoEmpaquetadoAltaForm(
            datos_alta(
                categoria,
                es_fraccionable="on",
                codigo_fraccionado="FIJ-9001-F",
            )
        )
        assert form.is_valid(), form.errors

        paquete, fraccionado = form.save()

        assert fraccionado is not None
        assert fraccionado.codigo == "FIJ-9001-F"
        assert fraccionado.paquete_origen_id == paquete.pk
        assert fraccionado.cantidad_stock == 0
        # 2688 / 25 unidades por paquete
        assert fraccionado.precio_venta == Decimal("107.52")

    def test_el_alta_conjunta_es_atomica(self, formula, categoria, paquete):
        """
        Si la creación del fraccionado falla, tampoco queda el paquete.

        Se fuerza el choque de códigos saltando la validación del formulario,
        que es la situación real de dos usuarios dando de alta el mismo código
        en simultáneo: el primero valida, el segundo también, y uno de los dos
        falla al guardar.
        """
        antes = ProductoEmpaquetado.objects.count()

        form = ProductoEmpaquetadoAltaForm(
            datos_alta(
                categoria,
                es_fraccionable="on",
                codigo_fraccionado="FIJ-9001-F",
            )
        )
        assert form.is_valid(), form.errors

        # Se ocupa el código del fraccionado DESPUÉS de validar.
        ProductoFraccionado.crear_desde_paquete(paquete, "FIJ-9001-F")

        with pytest.raises(Exception):
            form.save()

        # El paquete no debe haber quedado suelto en la base.
        assert ProductoEmpaquetado.objects.count() == antes
        assert not ProductoEmpaquetado.objects.filter(codigo="FIJ-9001").exists()


# ############################################################################
# EDICIÓN DE PRODUCTO FRACCIONADO (CU-05)
# ############################################################################


class TestProductoFraccionadoForm:
    def test_solo_permite_editar_nombre_y_stock(self, fraccionado):
        """
        El resto de los atributos se heredan del paquete.

        Exponerlos como editables permitiría que un producto figure con dos
        marcas distintas según cómo se venda.
        """
        form = ProductoFraccionadoForm(instance=fraccionado)

        assert set(form.fields) == {"nombre", "cantidad_stock"}

    def test_stock_entero_es_valido_por_unidades(self, fraccionado):
        form = ProductoFraccionadoForm(
            {"nombre": fraccionado.nombre, "cantidad_stock": "340"},
            instance=fraccionado,
        )

        assert form.is_valid(), form.errors

    def test_stock_decimal_rechazado_por_unidades(self, fraccionado):
        """
        Medio tornillo no existe: un valor fraccionario sería un error de carga
        y no un dato real.
        """
        form = ProductoFraccionadoForm(
            {"nombre": fraccionado.nombre, "cantidad_stock": "340.5"},
            instance=fraccionado,
        )

        assert not form.is_valid()
        assert "cantidad_stock" in form.errors

    def test_stock_decimal_aceptado_por_peso(self, paquete_fraccionable, fraccionado):
        """
        Medio kilo de clavos sí es un dato válido.

        La medición se toma del paquete, que es de donde el fraccionado la
        hereda.
        """
        paquete_fraccionable.medicion = "peso"
        paquete_fraccionable.save()
        fraccionado.refresh_from_db()

        form = ProductoFraccionadoForm(
            {"nombre": fraccionado.nombre, "cantidad_stock": "30.5"},
            instance=fraccionado,
        )

        assert form.is_valid(), form.errors


# ############################################################################
# UMBRAL MÍNIMO (RF-03)
# ############################################################################


class TestUmbralForm:
    def test_valor_entero_valido(self):
        form = UmbralForm({"umbral_minimo": "25"})

        assert form.is_valid(), form.errors
        assert form.cleaned_data["umbral_minimo"] == 25

    def test_cero_es_valido(self):
        """
        Un umbral de cero desactiva la alerta, que es un uso legítimo para
        productos que no se reponen.
        """
        form = UmbralForm({"umbral_minimo": "0"})

        assert form.is_valid(), form.errors

    def test_negativo_es_rechazado(self):
        form = UmbralForm({"umbral_minimo": "-5"})

        assert not form.is_valid()
        assert "umbral_minimo" in form.errors

    def test_decimal_es_rechazado(self):
        """
        El umbral se expresa siempre en unidades enteras, incluso para
        productos vendidos por peso: nadie define "reponer cuando queden menos
        de 5,5 kg".
        """
        form = UmbralForm({"umbral_minimo": "5.5"})

        assert not form.is_valid()
        assert "umbral_minimo" in form.errors


# ############################################################################
# FRACCIONAMIENTO (CU-10)
# ############################################################################


class TestFraccionarForm:
    def test_cantidad_dentro_del_stock_es_valida(self, paquete_fraccionable):
        form = FraccionarForm({"cantidad": "3"}, paquete=paquete_fraccionable)

        assert form.is_valid(), form.errors

    def test_cantidad_igual_al_stock_es_valida(self, paquete_fraccionable):
        """
        Fraccionar todo el stock disponible es una operación legítima: deja el
        paquete en cero, no en negativo.

        Es el borde donde un `>=` en lugar de un `>` rechazaría una operación
        válida.
        """
        form = FraccionarForm(
            {"cantidad": str(paquete_fraccionable.cantidad_stock)},
            paquete=paquete_fraccionable,
        )

        assert form.is_valid(), form.errors
        assert form.stock_restante == 0

    def test_cantidad_mayor_al_stock_es_rechazada(self, paquete_fraccionable):
        """
        El stock no puede quedar en negativo: sería un dato sin
        correspondencia física en el almacén.
        """
        form = FraccionarForm(
            {"cantidad": str(paquete_fraccionable.cantidad_stock + 1)},
            paquete=paquete_fraccionable,
        )

        assert not form.is_valid()
        assert "cantidad" in form.errors

    def test_cero_es_rechazado(self, paquete_fraccionable):
        form = FraccionarForm({"cantidad": "0"}, paquete=paquete_fraccionable)

        assert not form.is_valid()

    def test_negativo_es_rechazado(self, paquete_fraccionable):
        """
        Una cantidad negativa invertiría la operación, devolviendo unidades
        sueltas al paquete.
        """
        form = FraccionarForm({"cantidad": "-2"}, paquete=paquete_fraccionable)

        assert not form.is_valid()

    def test_unidades_resultantes_multiplica_por_el_contenido(self, paquete_fraccionable):
        """Tres cajas de cien clavos dan trescientas unidades."""
        form = FraccionarForm({"cantidad": "3"}, paquete=paquete_fraccionable)
        assert form.is_valid(), form.errors

        assert form.unidades_resultantes == Decimal("300")

    def test_stock_restante_descuenta_lo_fraccionado(self, paquete_fraccionable):
        form = FraccionarForm({"cantidad": "10"}, paquete=paquete_fraccionable)
        assert form.is_valid(), form.errors

        assert form.stock_restante == paquete_fraccionable.cantidad_stock - 10


# ############################################################################
# CATEGORÍAS
# ############################################################################


class TestCategoriaForm:
    def test_nombre_simple_es_valido(self, db):
        form = CategoriaForm({"nombre": "Plomeria"})

        assert form.is_valid(), form.errors

    def test_acepta_acentos_y_enie(self, db):
        """Los nombres van en español: sin esto, "Construcción" sería rechazada."""
        form = CategoriaForm({"nombre": "Construcción y Diseño"})

        assert form.is_valid(), form.errors

    def test_recorta_espacios_de_los_extremos(self, db):
        form = CategoriaForm({"nombre": "  Pinturas  "})

        assert form.is_valid(), form.errors
        assert form.cleaned_data["nombre"] == "Pinturas"

    def test_colapsa_espacios_internos(self, db):
        """
        "Materiales   varios" y "Materiales varios" son la misma categoría: sin
        normalizar, convivirían como dos entradas distintas.
        """
        form = CategoriaForm({"nombre": "Materiales   varios"})

        assert form.is_valid(), form.errors
        assert form.cleaned_data["nombre"] == "Materiales varios"

    @pytest.mark.parametrize("nombre", ["Pinturas!", "Herramientas@Casa", "Fijaciones#1", "A/B"])
    def test_rechaza_simbolos(self, db, nombre):
        """
        Los símbolos no aportan a un nombre de categoría y complicarían después
        las búsquedas y los filtros.
        """
        form = CategoriaForm({"nombre": nombre})

        assert not form.is_valid()
        assert "nombre" in form.errors

    def test_rechaza_nombre_vacio(self, db):
        form = CategoriaForm({"nombre": "   "})

        assert not form.is_valid()

    def test_rechaza_duplicado_exacto(self, categoria):
        form = CategoriaForm({"nombre": categoria.nombre})

        assert not form.is_valid()
        assert "nombre" in form.errors

    def test_rechaza_duplicado_con_otras_mayusculas(self, categoria):
        """
        "Fijaciones" y "fijaciones" son la misma categoría para quien usa el
        sistema, aunque para la base sean cadenas distintas.

        Es exactamente el problema que motivó pasar de texto libre a tabla.
        """
        form = CategoriaForm({"nombre": categoria.nombre.upper()})

        assert not form.is_valid()
        assert "nombre" in form.errors
