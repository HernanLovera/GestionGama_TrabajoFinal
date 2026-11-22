"""
Pruebas de los modelos del módulo de Inventario — Gestión Gama.

Escritas bajo TDD, únicamente a partir de la documentación del proyecto:
casos de uso extendidos, contratos, DSD, requisitos, modelo relacional
(docs/modelo_relacional.dbml) y decisiones del autor.

Cada prueba indica su caso de prueba entre corchetes [CP-NN]. La descripción,
las referencias, los pasos y el resultado esperado de cada caso están en
docs/pruebas/PRUEBAS_inventario_modelos.md.
"""

from contextlib import ExitStack, contextmanager
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import call, patch

import pytest
from django.core.exceptions import FieldDoesNotExist, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from freezegun import freeze_time

from apps.clientes.models import Cliente
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario import models as modelos_inventario
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Lote,
    Marca,
    Modelo,
    Producto,
    ProductoEmpaquetado,
    ProductoFraccionado,
    Tamano,
)
from apps.ventas.models import ItemReserva, OrdenPago, Reserva, Venta
from apps.ventas.tests.test_registro import en_otra_conexion
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.pedidos.models import ItemPedido, Pedido
from apps.proveedores.models import CatalogoPrecios, Consulta, Proveedor
from apps.roles.models import Rol

pytestmark = pytest.mark.django_db

CLASIFICACIONES = [Categoria, Marca, Modelo, Tamano]

SIN_STOCK = "Sin stock"
STOCK_BAJO = "Stock bajo"
STOCK_IDEAL = "Stock ideal"

# Puntos de contacto con otros módulos (docs/pruebas/Dependencias_externas_inventario.md).
# Se reemplazan donde se usan, dentro de inventario, y no donde se definen (D-39).
PEDIDO_PENDIENTE = "apps.inventario.models.producto_en_pedido_pendiente"  # DEP-01
CONSULTA_PENDIENTE = "apps.inventario.models.producto_en_consulta_pendiente"  # DEP-02
RESERVA_PENDIENTE = "apps.inventario.models.producto_en_reserva_pendiente"  # DEP-03
QUITAR_DE_DESCUENTOS = "apps.inventario.models.quitar_de_descuentos"  # DEP-04
REPOSICION = "apps.inventario.models.iniciar_reposicion_automatica"  # DEP-05
AVISO_A_DESCUENTOS = "apps.inventario.models.actualizar_descuento_expiracion"  # DEP-11


@contextmanager
def sin_pendientes():
    """
    Simula que el producto no participa de reservas pendientes (DEP-03) y el
    aviso a descuentos (DEP-04). Pedidos y consultas (DEP-01, DEP-02) son los
    reales, con un espía que registra a quién se les pregunta (D-1043).
    Devuelve los simuladores y los espías para poder verificar las llamadas.
    """
    with ExitStack() as pila:
        yield {
            "pedidos": pila.enter_context(
                patch(PEDIDO_PENDIENTE, wraps=modelos_inventario.producto_en_pedido_pendiente)
            ),
            "consultas": pila.enter_context(
                patch(CONSULTA_PENDIENTE, wraps=modelos_inventario.producto_en_consulta_pendiente)
            ),
            "reservas": pila.enter_context(patch(RESERVA_PENDIENTE, return_value=False)),
            "descuentos": pila.enter_context(patch(QUITAR_DE_DESCUENTOS)),
        }


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    from apps.comun.operaciones import operacion_realizada

    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


def reposiciones(anuncios):
    """Los anuncios de la reposición automática."""
    return [a for a in anuncios if a["operacion"] == "Reposición automática"]


def proveedor_con(producto):
    """Distribuidora Pérez S.R.L., activo, con el producto en su catálogo (LT-1)."""
    perez = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
    CatalogoPrecios.objects.create(proveedor=perez).items.create(
        cod_prod_prov="LT-1",
        nombre_producto=producto.nombre,
        cod_producto=producto.cod_producto,
        precio_compra=Decimal("1200.00"),
    )
    return perez


def campos_con_error(excinfo):
    """Campos señalados por una ValidationError (D-37)."""
    return set(excinfo.value.message_dict)


def escribir_sin_validar(instancia, **campos):
    """
    Escribe directo en la base, sin pasar por el modelo. Lo usan las pruebas
    de integración para comprobar que la propia base rechaza el dato (D-23).
    """
    type(instancia).objects.filter(pk=instancia.pk).update(**campos)


def datos_modificacion(paquete, **cambios):
    """Datos que recibe ProductoEmpaquetado.modificar() (CO-04), con cambios."""
    datos = {
        "nombre": paquete.nombre,
        "marca": paquete.marca,
        "modelo": paquete.modelo,
        "categoria": paquete.categoria,
        "tamano": paquete.tamano,
        "precio_compra": paquete.precio_compra,
        "cant_reposicion": paquete.cant_reposicion,
    }
    datos.update(cambios)
    return datos


def lotes_del_producto(producto):
    """Los lotes del producto leídos de la base, como (cantidad, fecha)."""
    return [
        (lote.cant_unidades, lote.fecha_expiracion)
        for lote in Lote.objects.filter(producto_id=producto.pk).order_by("fecha_expiracion")
    ]


def cambiar_stock(producto, cantidad):
    """
    Cambia el stock como lo hará un proceso del sistema (ventas, pedidos): el
    usuario ya no lo modifica a mano (D-179).
    """
    producto.cant_stock = cantidad
    producto.save()


# ############################################################################
# 1. ESTRUCTURA SEGÚN EL MODELO RELACIONAL
# ############################################################################


class TestEstructura:
    @staticmethod
    def verificar(clase, campo, **esperado):
        field = clase._meta.get_field(campo)
        for atributo, valor in esperado.items():
            assert getattr(field, atributo) == valor, f"{clase.__name__}.{campo}.{atributo}"

    def test_atributos_de_producto(self):
        """[CP-01]"""
        self.verificar(Producto, "cod_producto", max_length=20, unique=True, null=False)
        self.verificar(Producto, "nombre", max_length=100, null=False)
        self.verificar(Producto, "tipo_medicion", null=False)
        self.verificar(Producto, "precio_venta", max_digits=12, decimal_places=2, null=False)
        self.verificar(Producto, "cant_stock", max_digits=10, decimal_places=2, null=False)
        self.verificar(Producto, "es_expirable", null=False)
        self.verificar(Producto, "estado_stock", max_length=20)
        self.verificar(Producto, "baja", null=False, default=False)
        self.verificar(Producto, "tipo_producto", null=False)
        for relacion, destino in (
            ("categoria", Categoria),
            ("marca", Marca),
            ("modelo", Modelo),
            ("tamano", Tamano),
        ):
            self.verificar(Producto, relacion, null=False, related_model=destino)

    def test_atributos_de_producto_empaquetado(self):
        """[CP-02]"""
        self.verificar(ProductoEmpaquetado, "umbral_minimo", null=False)
        self.verificar(ProductoEmpaquetado, "es_fraccionable", null=False)
        self.verificar(
            ProductoEmpaquetado, "precio_compra", max_digits=10, decimal_places=2, null=False
        )
        self.verificar(
            ProductoEmpaquetado, "cant_paquete", max_digits=10, decimal_places=2, null=False
        )
        self.verificar(ProductoEmpaquetado, "cant_reposicion", null=False)

    def test_atributos_de_producto_fraccionado(self):
        """[CP-03]"""
        self.verificar(
            ProductoFraccionado,
            "producto_origen",
            one_to_one=True,
            related_model=ProductoEmpaquetado,
        )
        with pytest.raises(FieldDoesNotExist):
            ProductoFraccionado._meta.get_field("umbral_minimo")

    @pytest.mark.parametrize("clase", CLASIFICACIONES)
    def test_atributos_de_las_clasificaciones(self, clase):
        """[CP-04]"""
        self.verificar(clase, "nombre", max_length=30, null=False)
        self.verificar(clase, "baja", null=False, default=False)
        if clase is Categoria:
            self.verificar(Categoria, "padre", null=True, related_model=Categoria)

    def test_atributos_de_la_formula(self):
        """[CP-05]"""
        self.verificar(FormulaCalculo, "iva", null=False)
        self.verificar(FormulaCalculo, "ganancia", null=False)


# ############################################################################
# 2. FÓRMULA DE CÁLCULO — CU-23, CU-24, RF-06
# ############################################################################


class TestFormulaCalculo:
    def test_vigente_devuelve_siempre_la_misma_formula(self):
        """[CP-06]"""
        primera = FormulaCalculo.obtener_formula()
        segunda = FormulaCalculo.obtener_formula()

        assert primera.pk == segunda.pk
        assert FormulaCalculo.objects.count() == 1

    def test_valores_por_defecto(self):
        """[CP-07]"""
        formula = FormulaCalculo.obtener_formula()

        assert formula.iva == 21
        assert formula.ganancia == 103

    @pytest.mark.parametrize(
        "precio_compra, esperado",
        [
            (Decimal("1000.00"), Decimal("2240.00")),
            (Decimal("1.00"), Decimal("2.24")),
            (Decimal("250.50"), Decimal("561.12")),
        ],
    )
    def test_aplicar_calcula_el_precio_de_venta(self, formula, precio_compra, esperado):
        """[CP-08]"""
        assert formula.aplicar(precio_compra) == esperado

    def test_aplicar_redondea_a_dos_decimales(self, formula):
        """[CP-09]"""
        assert formula.aplicar(Decimal("0.33")) == Decimal("0.74")  # 0,7392

        # Justo en la mitad de un centavo, hacia arriba (redondeo comercial).
        formula.modificar(1, 24)  # factor 1,25: 0,025 y 0,075
        assert formula.aplicar(Decimal("0.02")) == Decimal("0.03")
        assert formula.aplicar(Decimal("0.06")) == Decimal("0.08")

    @pytest.mark.parametrize("iva, ganancia", [(1, 1), (99, 1), (10, 40), (21, 500)])
    def test_modificar_con_valores_validos(self, formula, iva, ganancia):
        """[CP-10]"""
        assert formula.modificar(iva, ganancia) is formula

        formula.refresh_from_db()
        assert (formula.iva, formula.ganancia) == (iva, ganancia)

    @pytest.mark.parametrize(
        "iva, ganancia, campo",
        [
            (0, 50, "iva"),
            (100, 50, "iva"),
            (10.5, 50, "iva"),
            (21, 0, "ganancia"),
            (21, 7.5, "ganancia"),
            (None, 50, "iva"),
            (21, None, "ganancia"),
        ],
    )
    def test_modificar_con_valores_invalidos(self, formula, iva, ganancia, campo):
        """[CP-11]"""
        with pytest.raises(ValidationError) as excinfo:
            formula.modificar(iva, ganancia)

        assert campo in campos_con_error(excinfo)
        # Ni el objeto con el que se trabaja ni el registro de la base cambian.
        for vigente in (formula, FormulaCalculo.objects.get(pk=formula.pk)):
            assert (vigente.iva, vigente.ganancia) == (21, 103)

    def test_modificar_recalcula_los_precios_de_todos_los_productos(
        self, formula, paquete, paquete_fraccionable, fraccionado, datos_paquete
    ):
        """[CP-12]"""
        dado_de_baja = ProductoEmpaquetado.crear(**dict(datos_paquete, cod_producto="TOR009"))
        with sin_pendientes():
            dado_de_baja.dar_baja()

        formula.modificar(10, 40)  # factor 1,50

        paquete.refresh_from_db()
        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        dado_de_baja.refresh_from_db()
        assert paquete.precio_venta == Decimal("1500.00")
        assert paquete_fraccionable.precio_venta == Decimal("1500.00")
        assert fraccionado.precio_venta == Decimal("15.00")
        # El recálculo omite los productos dados de baja: conserva su precio.
        assert dado_de_baja.precio_venta == Decimal("2240.00")

    def test_recalcular_precios_omite_productos_con_precio_de_compra_cero(
        self, formula, paquete, datos_paquete
    ):
        """[CP-13]"""
        sin_precio = ProductoEmpaquetado.crear(
            **dict(datos_paquete, cod_producto="SIN001", precio_compra=None)
        )
        formula.iva, formula.ganancia = 10, 40
        formula.save()

        formula.recalcular_precios()

        sin_precio.refresh_from_db()
        paquete.refresh_from_db()
        assert sin_precio.precio_venta == Decimal("0")
        assert paquete.precio_venta == Decimal("1500.00")

    @pytest.mark.parametrize("campo, valor", [("iva", 0), ("iva", 100), ("ganancia", 0)])
    def test_la_base_rechaza_valores_fuera_de_rango(self, formula, campo, valor):
        """[CP-14]"""
        with pytest.raises(IntegrityError), transaction.atomic():
            escribir_sin_validar(formula, **{campo: valor})

    @pytest.mark.parametrize(
        "ganancia, valido", [(9879, True), (9880, False)]  # factor 100 y 100,01
    )
    def test_formula_que_supera_el_precio_de_venta_maximo(
        self, formula, datos_paquete, ganancia, valido
    ):
        """[CP-116]"""
        producto = ProductoEmpaquetado.crear(
            **dict(datos_paquete, precio_compra=Decimal("99999999.99"))
        )

        if valido:
            formula.modificar(21, ganancia)
            producto.refresh_from_db()
            assert producto.precio_venta == Decimal("9999999999.00")
        else:
            with pytest.raises(ValidationError) as excinfo:
                formula.modificar(21, ganancia)
            assert "TOR001" in excinfo.value.messages[0]
            formula.refresh_from_db()
            producto.refresh_from_db()
            assert (formula.iva, formula.ganancia) == (21, 103)
            assert producto.precio_venta == Decimal("223999999.98")


# ############################################################################
# 3. CLASIFICACIONES — CU-07 a CU-14
# ############################################################################


class TestClasificaciones:
    @pytest.mark.parametrize("clase", CLASIFICACIONES)
    def test_crear_registra_la_clasificacion_activa(self, clase):
        """[CP-15]"""
        clasificacion = clase.objects.create(nombre="Pinturas")

        clasificacion.refresh_from_db()
        assert clasificacion.nombre == "Pinturas"
        assert clasificacion.baja is False

    @pytest.mark.parametrize("clase", CLASIFICACIONES)
    def test_largo_del_nombre(self, clase):
        """[CP-16]"""
        clase.objects.create(nombre="x" * 30)

        for invalido in ("x" * 31, "", None):
            with pytest.raises(ValidationError) as excinfo:
                clase.objects.create(nombre=invalido)
            assert "nombre" in campos_con_error(excinfo)

    @pytest.mark.parametrize("clase", CLASIFICACIONES)
    @pytest.mark.parametrize("repetido", ["Pinturas", "pinturas", "PINTURAS"])
    def test_nombre_repetido_entre_activas(self, clase, repetido):
        """[CP-17]"""
        clase.objects.create(nombre="Pinturas")

        with pytest.raises(ValidationError) as excinfo:
            clase.objects.create(nombre=repetido)

        assert "nombre" in campos_con_error(excinfo)
        assert clase.objects.filter(nombre__iexact="pinturas").count() == 1

    @pytest.mark.parametrize("clase", CLASIFICACIONES)
    def test_nombre_dado_de_baja_puede_reutilizarse(self, clase):
        """[CP-18]"""
        clase.objects.create(nombre="Pinturas").dar_baja()

        nueva = clase.objects.create(nombre="pinturas")

        assert nueva.baja is False
        assert clase.objects.filter(nombre__iexact="pinturas").count() == 2

    @pytest.mark.parametrize("clase", CLASIFICACIONES)
    def test_la_base_rechaza_nombres_repetidos_entre_activas(self, clase):
        """[CP-19]"""
        clase.objects.create(nombre="Pinturas")

        with pytest.raises(IntegrityError), transaction.atomic():
            clase.objects.bulk_create([clase(nombre="pinturas")])

    @pytest.mark.parametrize("clase", CLASIFICACIONES)
    def test_dar_baja_sin_productos_asignados(self, clase):
        """[CP-20]"""
        clasificacion = clase.objects.create(nombre="Pinturas")

        clasificacion.dar_baja()

        clasificacion.refresh_from_db()
        assert clasificacion.baja is True
        assert clase.objects.filter(pk=clasificacion.pk).exists()

    @pytest.mark.parametrize("nombre_fixture", ["categoria", "marca", "modelo", "tamano"])
    def test_dar_baja_con_un_producto_activo_asignado(self, request, paquete, nombre_fixture):
        """[CP-21]"""
        clasificacion = request.getfixturevalue(nombre_fixture)

        with pytest.raises(ValidationError):
            clasificacion.dar_baja()

        clasificacion.refresh_from_db()
        assert clasificacion.baja is False

    @pytest.mark.parametrize("nombre_fixture", ["categoria", "marca", "modelo", "tamano"])
    def test_productos_dados_de_baja_no_cuentan_como_asignados(
        self, request, paquete, nombre_fixture
    ):
        """[CP-22]"""
        clasificacion = request.getfixturevalue(nombre_fixture)
        assert paquete in list(clasificacion.productos_asignados())

        with sin_pendientes():
            paquete.dar_baja()

        assert paquete not in list(clasificacion.productos_asignados())
        clasificacion.dar_baja()
        clasificacion.refresh_from_db()
        assert clasificacion.baja is True


# ############################################################################
# 4. JERARQUÍA DE CATEGORÍAS — CU-07, CU-08, CO-10, CO-11
# ############################################################################


class TestCategorias:
    def test_crear_sin_padre_es_categoria_raiz(self):
        """[CP-23]"""
        raiz = Categoria.objects.create(nombre="Herramientas")

        assert raiz.padre is None

    def test_crear_con_padre_es_subcategoria(self):
        """[CP-24]"""
        raiz = Categoria.objects.create(nombre="Herramientas")

        sub = Categoria.objects.create(nombre="Manuales", padre=raiz)

        assert sub.padre == raiz
        assert list(raiz.subcategorias_activas()) == [sub]

    def test_profundidad_maxima(self):
        """[CP-25]"""
        raiz = Categoria.objects.create(nombre="Herramientas")
        sub = Categoria.objects.create(nombre="Eléctricas", padre=raiz)
        subsub = Categoria.objects.create(nombre="Taladros", padre=sub)

        with pytest.raises(ValidationError) as excinfo:
            Categoria.objects.create(nombre="Percutores", padre=subsub)

        assert "padre" in campos_con_error(excinfo)
        assert subsub.padre == sub

    @pytest.mark.parametrize("nombre", ["Herramientas", "herramientas", "HERRAMIENTAS"])
    def test_subcategoria_no_puede_llamarse_como_su_padre(self, nombre):
        """[CP-26]"""
        raiz = Categoria.objects.create(nombre="Herramientas")

        with pytest.raises(ValidationError) as excinfo:
            Categoria.objects.create(nombre=nombre, padre=raiz)

        assert "nombre" in campos_con_error(excinfo)

    def test_subcategoria_puede_llamarse_como_otra_categoria_raiz(self):
        """[CP-27]"""
        Categoria.objects.create(nombre="Pinturas")
        raiz = Categoria.objects.create(nombre="Herramientas")

        sub = Categoria.objects.create(nombre="pinturas", padre=raiz)

        assert sub.padre == raiz

    def test_subcategorias_hermanas_no_repiten_nombre(self):
        """[CP-28]"""
        raiz = Categoria.objects.create(nombre="Herramientas")
        hermana = Categoria.objects.create(nombre="Manuales", padre=raiz)

        with pytest.raises(ValidationError) as excinfo:
            Categoria.objects.create(nombre="MANUALES", padre=raiz)
        assert "nombre" in campos_con_error(excinfo)

        hermana.dar_baja()
        nueva = Categoria.objects.create(nombre="Manuales", padre=raiz)
        assert nueva.padre == raiz

    def test_subcategorias_de_padres_distintos_pueden_repetir_nombre(self):
        """[CP-29]"""
        herramientas = Categoria.objects.create(nombre="Herramientas")
        pinturas = Categoria.objects.create(nombre="Pinturas")
        Categoria.objects.create(nombre="Accesorios", padre=herramientas)

        sub = Categoria.objects.create(nombre="Accesorios", padre=pinturas)

        assert sub.padre == pinturas

    @pytest.mark.parametrize("repetido", ["Herramientas", "herramientas"])
    def test_categorias_raiz_no_repiten_nombre(self, repetido):
        """[CP-30]"""
        Categoria.objects.create(nombre="Herramientas")

        with pytest.raises(ValidationError) as excinfo:
            Categoria.objects.create(nombre=repetido)

        assert "nombre" in campos_con_error(excinfo)

    def test_dar_baja_con_subcategorias(self):
        """[CP-31]"""
        raiz = Categoria.objects.create(nombre="Herramientas")
        sub = Categoria.objects.create(nombre="Manuales", padre=raiz)

        with pytest.raises(ValidationError):
            raiz.dar_baja()
        raiz.refresh_from_db()
        assert raiz.baja is False

        sub.dar_baja()
        assert list(raiz.subcategorias_activas()) == []
        raiz.dar_baja()
        raiz.refresh_from_db()
        assert raiz.baja is True

    def test_la_base_rechaza_subcategorias_hermanas_repetidas(self):
        """[CP-32]"""
        raiz = Categoria.objects.create(nombre="Herramientas")
        Categoria.objects.create(nombre="Manuales", padre=raiz)

        with pytest.raises(IntegrityError), transaction.atomic():
            Categoria.objects.bulk_create([Categoria(nombre="manuales", padre=raiz)])


# ############################################################################
# 5. ALTA DE PRODUCTO EMPAQUETADO — CU-01, CO-02, RF-01
# ############################################################################


class TestAltaProductoEmpaquetado:
    def test_alta_registra_los_datos_ingresados(self, paquete, datos_paquete):
        """[CP-33]"""
        paquete.refresh_from_db()

        for campo in (
            "nombre",
            "cod_producto",
            "marca",
            "modelo",
            "categoria",
            "tamano",
            "tipo_medicion",
            "precio_compra",
            "es_fraccionable",
            "es_expirable",
            "cant_paquete",
            "cant_reposicion",
            "cant_stock",
            "umbral_minimo",
        ):
            assert getattr(paquete, campo) == datos_paquete[campo], campo
        assert paquete.baja is False
        assert paquete.tipo_producto == "Empaquetado"

    def test_alta_calcula_el_precio_de_venta(self, paquete):
        """[CP-34]"""
        paquete.refresh_from_db()

        assert paquete.precio_venta == Decimal("2240.00")
        assert paquete.calcular_precio_venta() == Decimal("2240.00")

    def test_alta_sin_precio_de_compra(self, datos_paquete):
        """[CP-35]"""
        datos_paquete.pop("precio_compra")

        producto = ProductoEmpaquetado.crear(**datos_paquete)

        producto.refresh_from_db()
        assert producto.precio_compra == Decimal("0")
        assert producto.precio_venta == Decimal("0")

    def test_precio_de_compra_cero_da_precio_de_venta_cero(self, formula, datos_paquete):
        """[CP-36]"""
        datos_paquete["precio_compra"] = None
        producto = ProductoEmpaquetado.crear(**datos_paquete)

        assert producto.calcular_precio_venta() == Decimal("0")

        formula.modificar(50, 200)
        producto.refresh_from_db()
        assert producto.calcular_precio_venta() == Decimal("0")
        assert producto.precio_venta == Decimal("0")

    def test_valores_por_defecto_de_los_datos_opcionales(self, datos_paquete):
        """[CP-37]"""
        for opcional in ("cant_stock", "umbral_minimo", "cant_reposicion"):
            datos_paquete.pop(opcional)

        producto = ProductoEmpaquetado.crear(**datos_paquete)

        producto.refresh_from_db()
        assert producto.cant_stock == Decimal("0")
        assert producto.umbral_minimo == 30
        assert producto.cant_reposicion == 50

    @pytest.mark.parametrize(
        "campo",
        [
            "nombre",
            "cod_producto",
            "marca",
            "modelo",
            "categoria",
            "tamano",
            "tipo_medicion",
            "cant_paquete",
        ],
    )
    def test_alta_sin_un_dato_obligatorio(self, datos_paquete, campo):
        """[CP-38]"""
        datos_paquete[campo] = None

        with pytest.raises(ValidationError) as excinfo:
            ProductoEmpaquetado.crear(**datos_paquete)

        assert campo in campos_con_error(excinfo)
        assert not Producto.objects.exists()

    @pytest.mark.parametrize(
        "codigo, valido",
        [
            ("TOR001", True),
            ("7791234567890", True),
            ("A1", True),
            ("a1", False),
            ("tor001", False),
            ("Tor001", False),
            ("TOR 001", False),
            (" TOR001", False),
            ("TOR-001", False),
            ("TOR001-F", False),
            ("TOR#01", False),
            ("TOR.01", False),
            ("", False),
        ],
    )
    def test_formato_del_codigo(self, datos_paquete, codigo, valido):
        """[CP-39]"""
        datos_paquete["cod_producto"] = codigo

        if valido:
            assert ProductoEmpaquetado.crear(**datos_paquete).cod_producto == codigo
        else:
            with pytest.raises(ValidationError) as excinfo:
                ProductoEmpaquetado.crear(**datos_paquete)
            assert "cod_producto" in campos_con_error(excinfo)

    @pytest.mark.parametrize("codigo_existente", ["CLV001", "CLV001F"])
    def test_codigo_repetido(self, paquete_fraccionable, datos_paquete, codigo_existente):
        """[CP-40]"""
        datos_paquete["cod_producto"] = codigo_existente

        with pytest.raises(ValidationError) as excinfo:
            ProductoEmpaquetado.crear(**datos_paquete)

        assert "cod_producto" in campos_con_error(excinfo)
        assert Producto.objects.filter(cod_producto=codigo_existente).count() == 1

    def test_largo_del_nombre(self, datos_paquete):
        """[CP-41]"""
        ProductoEmpaquetado.crear(**dict(datos_paquete, nombre="x" * 100))

        with pytest.raises(ValidationError) as excinfo:
            ProductoEmpaquetado.crear(
                **dict(datos_paquete, cod_producto="TOR002", nombre="x" * 101)
            )
        assert "nombre" in campos_con_error(excinfo)

    @pytest.mark.parametrize(
        "tipo, valido", [("Unidades", True), ("Peso", True), ("Litros", False), ("", False)]
    )
    def test_tipo_de_medicion(self, datos_paquete, tipo, valido):
        """[CP-42]"""
        datos_paquete["tipo_medicion"] = tipo

        if valido:
            assert ProductoEmpaquetado.crear(**datos_paquete).tipo_medicion == tipo
        else:
            with pytest.raises(ValidationError) as excinfo:
                ProductoEmpaquetado.crear(**datos_paquete)
            assert "tipo_medicion" in campos_con_error(excinfo)

    @pytest.mark.parametrize(
        "tipo, contenido, valido",
        [
            ("Unidades", Decimal("1"), True),
            ("Unidades", Decimal("50"), True),
            ("Unidades", Decimal("2.5"), False),
            ("Unidades", Decimal("0"), False),
            ("Unidades", Decimal("-1"), False),
            ("Peso", Decimal("0.25"), True),
            ("Peso", Decimal("25"), True),
            ("Peso", Decimal("0.125"), False),
            ("Peso", Decimal("0"), False),
        ],
    )
    def test_contenido_del_paquete(self, datos_paquete, tipo, contenido, valido):
        """[CP-43]"""
        datos_paquete.update(tipo_medicion=tipo, cant_paquete=contenido)

        if valido:
            assert ProductoEmpaquetado.crear(**datos_paquete).cant_paquete == contenido
        else:
            with pytest.raises(ValidationError) as excinfo:
                ProductoEmpaquetado.crear(**datos_paquete)
            assert "cant_paquete" in campos_con_error(excinfo)

    @pytest.mark.parametrize(
        "cantidad, valido", [(1, True), (50, True), (0, False), (-5, False), (2.5, False)]
    )
    def test_cantidad_de_reposicion(self, datos_paquete, cantidad, valido):
        """[CP-44]"""
        datos_paquete["cant_reposicion"] = cantidad

        if valido:
            assert ProductoEmpaquetado.crear(**datos_paquete).cant_reposicion == cantidad
        else:
            with pytest.raises(ValidationError) as excinfo:
                ProductoEmpaquetado.crear(**datos_paquete)
            assert "cant_reposicion" in campos_con_error(excinfo)

    @pytest.mark.parametrize(
        "tipo, stock, valido",
        [
            ("Unidades", Decimal("0"), True),
            ("Unidades", Decimal("15"), True),
            ("Unidades", Decimal("-1"), False),
            ("Unidades", Decimal("10.5"), False),
            ("Peso", Decimal("12"), True),
            ("Peso", Decimal("12.5"), False),
        ],
    )
    def test_cantidad_en_stock(self, datos_paquete, tipo, stock, valido):
        """[CP-45]"""
        datos_paquete.update(tipo_medicion=tipo, cant_stock=stock)

        if valido:
            assert ProductoEmpaquetado.crear(**datos_paquete).cant_stock == stock
        else:
            with pytest.raises(ValidationError) as excinfo:
                ProductoEmpaquetado.crear(**datos_paquete)
            assert "cant_stock" in campos_con_error(excinfo)

    @pytest.mark.parametrize(
        "precio, valido",
        [
            (Decimal("0.01"), True),
            (Decimal("1500.50"), True),
            (Decimal("99999999.99"), True),
            (Decimal("-10.00"), False),
            (Decimal("10.555"), False),
            (Decimal("100000000.00"), False),
        ],
    )
    def test_precio_de_compra(self, datos_paquete, precio, valido):
        """[CP-46]"""
        datos_paquete["precio_compra"] = precio

        if valido:
            assert ProductoEmpaquetado.crear(**datos_paquete).precio_compra == precio
        else:
            with pytest.raises(ValidationError) as excinfo:
                ProductoEmpaquetado.crear(**datos_paquete)
            assert "precio_compra" in campos_con_error(excinfo)

    @pytest.mark.parametrize("umbral, valido", [(0, True), (30, True), (-1, False), (2.5, False)])
    def test_umbral_minimo(self, datos_paquete, umbral, valido):
        """[CP-47]"""
        datos_paquete["umbral_minimo"] = umbral

        if valido:
            assert ProductoEmpaquetado.crear(**datos_paquete).umbral_minimo == umbral
        else:
            with pytest.raises(ValidationError) as excinfo:
                ProductoEmpaquetado.crear(**datos_paquete)
            assert "umbral_minimo" in campos_con_error(excinfo)

    @pytest.mark.parametrize(
        "stock, umbral, estado",
        [
            (Decimal("40"), 10, STOCK_IDEAL),
            (Decimal("5"), 10, STOCK_BAJO),
            (Decimal("0"), 10, SIN_STOCK),
        ],
    )
    def test_alta_registra_el_estado_de_stock(self, datos_paquete, stock, umbral, estado):
        """[CP-48]"""
        datos_paquete.update(cant_stock=stock, umbral_minimo=umbral)

        producto = ProductoEmpaquetado.crear(**datos_paquete)

        producto.refresh_from_db()
        assert producto.estado_stock == estado

    @pytest.mark.parametrize(
        "ganancia, precio, venta",
        [
            (19879, Decimal("49999999.99"), Decimal("9999999998.00")),  # factor 200
            (19879, Decimal("50000000.00"), None),  # factor 200: supera
            (9979, Decimal("99009900.99"), Decimal("9999999999.99")),  # factor 101: justo el máximo
        ],
    )
    def test_precio_de_venta_fuera_de_rango(self, formula, datos_paquete, ganancia, precio, venta):
        """[CP-114]"""
        formula.modificar(21, ganancia)
        datos_paquete["precio_compra"] = precio

        if venta is not None:
            producto = ProductoEmpaquetado.crear(**datos_paquete)
            producto.refresh_from_db()
            assert producto.precio_venta == venta
        else:
            with pytest.raises(ValidationError) as excinfo:
                ProductoEmpaquetado.crear(**datos_paquete)
            assert "precio_compra" in campos_con_error(excinfo)
            assert not Producto.objects.exists()


# ############################################################################
# 6. ESTADO DE STOCK DEL EMPAQUETADO — RF-03
# ############################################################################


class TestEstadoStockEmpaquetado:
    @pytest.mark.parametrize(
        "stock, umbral, estado",
        [
            (Decimal("31"), 30, STOCK_IDEAL),
            (Decimal("30"), 30, STOCK_IDEAL),
            (Decimal("29"), 30, STOCK_BAJO),
            (Decimal("1"), 30, STOCK_BAJO),
            (Decimal("0"), 30, SIN_STOCK),
            (Decimal("0"), 0, SIN_STOCK),
            (Decimal("1"), 0, STOCK_IDEAL),
        ],
    )
    def test_calcular_estado_stock(self, paquete, stock, umbral, estado):
        """[CP-49]"""
        paquete.cant_stock = stock
        paquete.umbral_minimo = umbral

        assert paquete.calcular_estado_stock() == estado


# ############################################################################
# 7. ALTA DEL PRODUCTO FRACCIONADO — CU-04, CO-02, RF-02
# ############################################################################


class TestAltaProductoFraccionado:
    def test_paquete_fraccionable_crea_su_fraccionado(self, paquete_fraccionable):
        """[CP-50]"""
        fraccionado = paquete_fraccionable.producto_fraccionado

        assert isinstance(fraccionado, ProductoFraccionado)
        assert fraccionado.producto_origen == paquete_fraccionable

    def test_nombre_y_codigo_del_fraccionado(self, paquete_fraccionable, fraccionado):
        """[CP-51]"""
        assert fraccionado.nombre == "Caja de clavos 2 pulgadas - a granel"
        assert fraccionado.cod_producto == "CLV001F"

    @pytest.mark.parametrize("nombre_fixture", ["paquete_fraccionable", "paquete_expirable"])
    def test_hereda_los_datos_del_paquete(self, request, nombre_fixture):
        """[CP-52]"""
        paquete = request.getfixturevalue(nombre_fixture)
        fraccionado = paquete.producto_fraccionado
        fraccionado.refresh_from_db()

        for campo in ("marca", "modelo", "categoria", "tamano", "tipo_medicion", "es_expirable"):
            assert getattr(fraccionado, campo) == getattr(paquete, campo), campo

    def test_estado_inicial_del_fraccionado(self, fraccionado):
        """[CP-53]"""
        fraccionado.refresh_from_db()

        assert fraccionado.cant_stock == Decimal("0")
        assert fraccionado.estado_stock == SIN_STOCK
        assert fraccionado.tipo_producto == "Fraccionado"
        assert fraccionado.baja is False

    def test_precio_del_fraccionado(self, fraccionado, fraccionado_por_peso):
        """[CP-54]"""
        assert fraccionado.precio_venta == Decimal("22.40")  # 2240,00 / 100
        assert fraccionado.calcular_precio_venta() == Decimal("22.40")
        assert fraccionado_por_peso.precio_venta == Decimal("448.00")  # 11200,00 / 25 kg

    def test_paquete_no_fraccionable_no_crea_fraccionado(self, paquete):
        """[CP-55]"""
        assert not ProductoFraccionado.objects.filter(producto_origen=paquete).exists()

    def test_fraccionable_sin_codigo_del_fraccionado(self, datos_paquete):
        """[CP-56]"""
        datos_paquete.update(es_fraccionable=True, cod_fraccionable=None)

        with pytest.raises(ValidationError) as excinfo:
            ProductoEmpaquetado.crear(**datos_paquete)

        assert "cod_fraccionable" in campos_con_error(excinfo)
        assert not Producto.objects.exists()

    def test_codigo_del_fraccionado_repetido(self, paquete, datos_paquete):
        """[CP-57]"""
        datos_paquete.update(
            cod_producto="CLV002", es_fraccionable=True, cod_fraccionable=paquete.cod_producto
        )

        with pytest.raises(ValidationError) as excinfo:
            ProductoEmpaquetado.crear(**datos_paquete)

        assert "cod_fraccionable" in campos_con_error(excinfo)
        assert not Producto.objects.filter(cod_producto="CLV002").exists()

    @pytest.mark.parametrize("codigo", ["CLV-001F", "CLV 001F", "CLV#1", "clv001f"])
    def test_formato_del_codigo_del_fraccionado(self, datos_paquete, codigo):
        """[CP-58]"""
        datos_paquete.update(es_fraccionable=True, cod_fraccionable=codigo)

        with pytest.raises(ValidationError) as excinfo:
            ProductoEmpaquetado.crear(**datos_paquete)

        assert "cod_fraccionable" in campos_con_error(excinfo)

    def test_nombre_compuesto_de_cien_caracteres(self, datos_paquete):
        """[CP-59]"""
        datos_paquete.update(nombre="x" * 89, es_fraccionable=True, cod_fraccionable="TOR001F")

        paquete = ProductoEmpaquetado.crear(**datos_paquete)

        assert len(paquete.producto_fraccionado.nombre) == 100

    def test_la_base_rechaza_dos_fraccionados_del_mismo_paquete(
        self, paquete_fraccionable, fraccionado_por_peso
    ):
        """[CP-60]"""
        with pytest.raises(IntegrityError), transaction.atomic():
            escribir_sin_validar(fraccionado_por_peso, producto_origen=paquete_fraccionable)

    def test_codigo_de_fraccionado_en_un_paquete_no_fraccionable(self, datos_paquete):
        """[CP-113]"""
        datos_paquete.update(es_fraccionable=False, cod_fraccionable="TOR001F")

        with pytest.raises(ValidationError) as excinfo:
            ProductoEmpaquetado.crear(**datos_paquete)

        assert "cod_fraccionable" in campos_con_error(excinfo)
        assert not Producto.objects.exists()

    def test_precio_del_fraccionado_redondea_la_mitad_hacia_arriba(self, datos_paquete):
        """[CP-119]"""
        datos_paquete.update(
            precio_compra=Decimal("0.11"),
            cant_paquete=Decimal("10"),
            es_fraccionable=True,
            cod_fraccionable="TOR001F",
        )

        paquete = ProductoEmpaquetado.crear(**datos_paquete)

        assert paquete.precio_venta == Decimal("0.25")  # 0,2464
        assert paquete.producto_fraccionado.precio_venta == Decimal("0.03")  # 0,025


# ############################################################################
# 8. MODIFICACIÓN DEL EMPAQUETADO — CU-02, CO-04, D-179
# ############################################################################


class TestModificarEmpaquetado:
    def test_modifica_los_datos_permitidos(self, paquete):
        """[CP-61]"""
        nuevos = {
            "nombre": "Caja de tornillos 6x40 x100",
            "marca": Marca.objects.create(nombre="Fischer"),
            "modelo": Modelo.objects.create(nombre="F640"),
            "categoria": Categoria.objects.create(nombre="Tornillería"),
            "tamano": Tamano.objects.create(nombre="6x50 mm"),
            "precio_compra": Decimal("1200.00"),
            "cant_reposicion": 30,
        }

        paquete.modificar(**nuevos)

        paquete.refresh_from_db()
        for campo, valor in nuevos.items():
            assert getattr(paquete, campo) == valor, campo
        assert paquete.cant_stock == Decimal("40")  # el stock no se modifica (D-179)

    def test_recalcula_el_precio_de_venta(self, paquete):
        """[CP-62]"""
        paquete.modificar(**datos_modificacion(paquete, precio_compra=Decimal("2000.00")))

        paquete.refresh_from_db()
        assert paquete.precio_venta == Decimal("4480.00")

    def test_propaga_los_cambios_al_fraccionado(self, paquete_fraccionable, fraccionado):
        """[CP-63]"""
        nueva_marca = Marca.objects.create(nombre="Fischer")
        nuevo_modelo = Modelo.objects.create(nombre="F640")
        nueva_categoria = Categoria.objects.create(nombre="Clavos")
        nuevo_tamano = Tamano.objects.create(nombre="3 pulgadas")

        paquete_fraccionable.modificar(
            **datos_modificacion(
                paquete_fraccionable,
                marca=nueva_marca,
                modelo=nuevo_modelo,
                categoria=nueva_categoria,
                tamano=nuevo_tamano,
                precio_compra=Decimal("2000.00"),
            )
        )

        fraccionado.refresh_from_db()
        assert fraccionado.marca == nueva_marca
        assert fraccionado.modelo == nuevo_modelo
        assert fraccionado.categoria == nueva_categoria
        assert fraccionado.tamano == nuevo_tamano
        assert fraccionado.precio_venta == Decimal("44.80")  # 4480,00 / 100

    def test_no_altera_los_datos_propios_del_fraccionado(self, paquete_fraccionable, fraccionado):
        """[CP-64]"""
        fraccionado.modificar("Clavos sueltos")
        cambiar_stock(fraccionado, Decimal("7"))

        paquete_fraccionable.modificar(
            **datos_modificacion(paquete_fraccionable, nombre="Caja de clavos")
        )

        fraccionado.refresh_from_db()
        assert fraccionado.nombre == "Clavos sueltos"
        assert fraccionado.cant_stock == Decimal("7")

    def test_precio_de_compra_vacio_o_cero(self, paquete_fraccionable, fraccionado):
        """[CP-65]"""
        with pytest.raises(ValidationError) as excinfo:
            paquete_fraccionable.modificar(
                **datos_modificacion(paquete_fraccionable, precio_compra=None)
            )
        assert "precio_compra" in campos_con_error(excinfo)
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.precio_venta == Decimal("2240.00")
        assert fraccionado.precio_venta == Decimal("22.40")

        paquete_fraccionable.modificar(
            **datos_modificacion(paquete_fraccionable, precio_compra=Decimal("0"))
        )
        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.precio_compra == Decimal("0")
        assert paquete_fraccionable.precio_venta == Decimal("0")
        assert fraccionado.precio_venta == Decimal("0")

    @pytest.mark.parametrize(
        "campo, valor",
        [
            ("precio_compra", Decimal("-5.00")),
            ("precio_compra", Decimal("5.555")),
            ("cant_reposicion", 0),
            ("nombre", ""),
            ("nombre", "x" * 101),
            ("marca", None),
            # Datos vacíos: todos los datos modificables son obligatorios (D-61)
            ("nombre", None),
            ("modelo", None),
            ("categoria", None),
            ("tamano", None),
            ("cant_reposicion", None),
        ],
    )
    def test_datos_invalidos_no_modifican_el_producto(self, paquete, campo, valor):
        """[CP-67]"""
        with pytest.raises(ValidationError) as excinfo:
            paquete.modificar(**datos_modificacion(paquete, **{campo: valor}))

        assert campo in campos_con_error(excinfo)
        # Ni el objeto con el que se trabaja ni el registro de la base cambian.
        for producto in (paquete, ProductoEmpaquetado.objects.get(pk=paquete.pk)):
            assert producto.nombre == "Caja de tornillos 6x40"
            assert producto.cant_stock == Decimal("40")
            assert producto.precio_compra == Decimal("1000.00")
            assert producto.cant_reposicion == 20

    @pytest.mark.parametrize(
        "precio, valido", [(Decimal("49999999.99"), True), (Decimal("50000000.00"), False)]
    )
    def test_precio_de_venta_fuera_de_rango_al_modificar(self, formula, paquete, precio, valido):
        """[CP-115]"""
        formula.modificar(21, 19879)  # factor 200
        datos = datos_modificacion(paquete, precio_compra=precio)

        if valido:
            paquete.modificar(**datos)
            paquete.refresh_from_db()
            assert paquete.precio_venta == Decimal("9999999998.00")
        else:
            with pytest.raises(ValidationError) as excinfo:
                paquete.modificar(**datos)
            assert "precio_compra" in campos_con_error(excinfo)
            paquete.refresh_from_db()
            assert paquete.precio_compra == Decimal("1000.00")


# ############################################################################
# 9. UMBRAL MÍNIMO — CU-26, CO-31
# ############################################################################


class TestModificarUmbral:
    def test_modifica_el_umbral_y_recalcula_el_estado(self, paquete):
        """[CP-68]"""
        producto = paquete.modificar_umbral(50)

        assert producto == paquete
        assert producto.umbral_minimo == 50
        assert producto.estado_stock == STOCK_BAJO
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 50
        assert paquete.cant_stock == Decimal("40")
        assert paquete.estado_stock == STOCK_BAJO

    @pytest.mark.parametrize(
        "umbral, valido", [(0, True), (-1, False), (2.5, False), (None, False)]
    )
    def test_valores_del_umbral(self, paquete, umbral, valido):
        """[CP-69]"""
        if valido:
            paquete.modificar_umbral(umbral)
            paquete.refresh_from_db()
            assert paquete.umbral_minimo == umbral
        else:
            with pytest.raises(ValidationError) as excinfo:
                paquete.modificar_umbral(umbral)
            assert "umbral_minimo" in campos_con_error(excinfo)
            # Ni el objeto con el que se trabaja ni el registro de la base cambian.
            for producto in (paquete, ProductoEmpaquetado.objects.get(pk=paquete.pk)):
                assert producto.umbral_minimo == 10


# ############################################################################
# 10. FRACCIONAR — CU-25, CO-29, RF-04
# ############################################################################


class TestFraccionar:
    def test_unidades_al_fraccionar(self, paquete_fraccionable, paquete_por_peso):
        """[CP-70]"""
        assert paquete_fraccionable.unidades_al_fraccionar(2) == Decimal("200")
        assert paquete_por_peso.unidades_al_fraccionar(2) == Decimal("50")

    def test_un_paquete_no_fraccionable_no_se_puede_fraccionar(self, paquete):
        """[CP-71]"""
        with pytest.raises(ValidationError):
            paquete.unidades_al_fraccionar(1)

    @pytest.mark.parametrize(
        "cantidad, unidades_esperadas, stock, estado",
        [
            (35, Decimal("3500"), Decimal("5"), STOCK_BAJO),  # 40 - 35 = 5, umbral 10
            (40, Decimal("4000"), Decimal("0"), SIN_STOCK),  # todo el stock (valor límite)
        ],
    )
    def test_descontar_stock(
        self, paquete_fraccionable, cantidad, unidades_esperadas, stock, estado
    ):
        """[CP-72]"""
        unidades = paquete_fraccionable.descontar_stock(cantidad)

        assert unidades == unidades_esperadas  # paquetes × 100 unidades
        paquete_fraccionable.refresh_from_db()
        assert paquete_fraccionable.cant_stock == stock
        assert paquete_fraccionable.estado_stock == estado

    @pytest.mark.parametrize("cantidad", [0, -1, 1.5, 41])
    def test_descontar_stock_invalido(self, paquete_fraccionable, cantidad):
        """[CP-73]"""
        with pytest.raises(ValidationError) as excinfo:
            paquete_fraccionable.descontar_stock(cantidad)

        assert "cantidad_a_fraccionar" in campos_con_error(excinfo)
        for producto in (
            paquete_fraccionable,
            ProductoEmpaquetado.objects.get(pk=paquete_fraccionable.pk),
        ):
            assert producto.cant_stock == Decimal("40")

    def test_aumentar_stock(self, fraccionado):
        """[CP-74]"""
        producto = fraccionado.aumentar_stock(Decimal("200"))

        assert producto is fraccionado
        fraccionado.refresh_from_db()
        assert fraccionado.cant_stock == Decimal("200")
        assert fraccionado.estado_stock == STOCK_IDEAL

    @pytest.mark.parametrize(
        "nombre_fixture, cantidad, valido",
        [
            ("fraccionado", Decimal("5"), True),
            ("fraccionado", Decimal("2.5"), False),
            ("fraccionado", Decimal("0"), False),
            ("fraccionado", Decimal("-3"), False),
            ("fraccionado_por_peso", Decimal("12.25"), True),
            ("fraccionado_por_peso", Decimal("12.255"), False),
        ],
    )
    def test_aumentar_stock_valores(self, request, nombre_fixture, cantidad, valido):
        """[CP-75]"""
        fraccionado = request.getfixturevalue(nombre_fixture)

        if valido:
            fraccionado.aumentar_stock(cantidad)
            fraccionado.refresh_from_db()
            assert fraccionado.cant_stock == cantidad
        else:
            with pytest.raises(ValidationError) as excinfo:
                fraccionado.aumentar_stock(cantidad)
            assert "cant_stock" in campos_con_error(excinfo)
            for producto in (fraccionado, ProductoFraccionado.objects.get(pk=fraccionado.pk)):
                assert producto.cant_stock == Decimal("0")

    def test_fraccionar(self, paquete_fraccionable, fraccionado):
        """[CP-120]"""
        resultado = paquete_fraccionable.fraccionar(3)

        assert resultado == (paquete_fraccionable, fraccionado, None)
        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.cant_stock == Decimal("37")
        assert paquete_fraccionable.estado_stock == STOCK_IDEAL
        assert fraccionado.cant_stock == Decimal("300")
        assert fraccionado.estado_stock == STOCK_IDEAL
        assert not Lote.objects.exists()

    @pytest.mark.parametrize("cantidad", [0, 41])
    def test_fraccionar_cantidad_invalida(self, paquete_fraccionable, fraccionado, cantidad):
        """[CP-121]"""
        with pytest.raises(ValidationError) as excinfo:
            paquete_fraccionable.fraccionar(cantidad)

        assert "cantidad_a_fraccionar" in campos_con_error(excinfo)
        for producto, stock in ((paquete_fraccionable, "40"), (fraccionado, "0")):
            assert producto.cant_stock == Decimal(stock)
            producto.refresh_from_db()
            assert producto.cant_stock == Decimal(stock)

    def test_fraccionar_un_producto_no_fraccionable(self, paquete):
        """[CP-121]"""
        with pytest.raises(ValidationError):
            paquete.fraccionar(1)

        paquete.refresh_from_db()
        assert paquete.cant_stock == Decimal("40")

    def test_fraccionar_un_producto_dado_de_baja(self, paquete_fraccionable, fraccionado):
        """[CP-121]"""
        with sin_pendientes():
            paquete_fraccionable.dar_baja()

        with pytest.raises(ValidationError):
            paquete_fraccionable.fraccionar(1)

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.cant_stock == Decimal("40")
        assert fraccionado.cant_stock == Decimal("0")

    def test_fraccionar_un_producto_que_otro_dio_de_baja_mientras_tanto(
        self, paquete_fraccionable, fraccionado
    ):
        """[CP-1632]"""
        # La pantalla lo leyó activo; antes de fraccionar, otro usuario lo da de baja.
        leido = ProductoEmpaquetado.objects.get(pk=paquete_fraccionable.pk)
        with sin_pendientes():
            paquete_fraccionable.dar_baja()

        with pytest.raises(ValidationError) as excinfo:
            leido.fraccionar(1)

        assert excinfo.value.messages == ["No se puede fraccionar: el producto está dado de baja."]
        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert (paquete_fraccionable.baja, fraccionado.baja) == (True, True)
        assert paquete_fraccionable.cant_stock == Decimal("40")
        assert fraccionado.cant_stock == Decimal("0")

    @pytest.mark.parametrize("con_lote", [True, False], ids=["con_lote", "sin_lotes"])
    def test_fraccionar_un_expirable_descuenta_sus_lotes_y_propone(
        self, paquete_expirable, con_lote
    ):
        """[CP-122]"""
        vence = date(2026, 11, 30)
        if con_lote:
            paquete_expirable.cargar_lotes([(Decimal("40"), vence)], fecha=date(2026, 10, 18))

        _, fraccionado, propuesta = paquete_expirable.fraccionar(2)

        if con_lote:
            assert propuesta == [(vence, Decimal("200"))]
            assert lotes_del_producto(paquete_expirable) == [(Decimal("38"), vence)]
        else:
            assert propuesta == []
            assert propuesta is not None
        assert lotes_del_producto(fraccionado) == []
        paquete_expirable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_expirable.cant_stock == Decimal("38")
        assert fraccionado.cant_stock == Decimal("200")

    def test_falla_del_aviso_a_descuentos_al_fraccionar(self, paquete_expirable):
        """[CP-123]"""
        fraccionado = paquete_expirable.producto_fraccionado
        vence = timezone.localdate() + timedelta(days=60)
        paquete_expirable.cargar_lotes([(Decimal("40"), vence)])

        with patch(AVISO_A_DESCUENTOS, side_effect=RuntimeError("Falla del módulo")):
            with pytest.raises(RuntimeError):
                paquete_expirable.fraccionar(2)

        for producto, stock in ((paquete_expirable, "40"), (fraccionado, "0")):
            assert producto.cant_stock == Decimal(stock)
            producto.refresh_from_db()
            assert producto.cant_stock == Decimal(stock)
        assert lotes_del_producto(paquete_expirable) == [(Decimal("40"), vence)]


# ############################################################################
# 11. MODIFICACIÓN DEL FRACCIONADO — CU-05, CO-08, D-179
# ############################################################################


class TestModificarFraccionado:
    def test_modifica_el_nombre(self, fraccionado):
        """[CP-76]"""
        fraccionado.modificar("Clavos sueltos 2 pulgadas")

        fraccionado.refresh_from_db()
        assert fraccionado.nombre == "Clavos sueltos 2 pulgadas"
        assert fraccionado.cant_stock == Decimal("0")  # el stock no se modifica (D-179)

    @pytest.mark.parametrize("nombre", ["", None])
    def test_datos_invalidos(self, fraccionado, nombre):
        """[CP-77]"""
        with pytest.raises(ValidationError) as excinfo:
            fraccionado.modificar(nombre)

        assert "nombre" in campos_con_error(excinfo)
        # Ni el objeto con el que se trabaja ni el registro de la base cambian.
        for producto in (fraccionado, ProductoFraccionado.objects.get(pk=fraccionado.pk)):
            assert producto.nombre == "Caja de clavos 2 pulgadas - a granel"


# ############################################################################
# 12. ESTADO DE STOCK DEL FRACCIONADO — D-03, D-12
# ############################################################################


class TestEstadoStockFraccionado:
    @pytest.mark.parametrize(
        "nombre_fixture, stock, estado",
        [
            ("fraccionado", Decimal("0"), SIN_STOCK),
            ("fraccionado", Decimal("1"), STOCK_IDEAL),
            ("fraccionado", Decimal("500"), STOCK_IDEAL),
            ("fraccionado_por_peso", Decimal("0.01"), STOCK_IDEAL),
        ],
    )
    def test_calcular_estado_stock(self, request, nombre_fixture, stock, estado):
        """[CP-80]"""
        fraccionado = request.getfixturevalue(nombre_fixture)
        fraccionado.cant_stock = stock

        assert fraccionado.calcular_estado_stock() == estado
        assert fraccionado.calcular_estado_stock() != STOCK_BAJO


# ############################################################################
# 13. BAJA DE PRODUCTOS — CU-03, CU-06, CO-06
# ############################################################################


class TestBajaProductos:
    def test_baja_del_paquete_y_su_fraccionado(self, paquete_fraccionable, fraccionado):
        """[CP-81]"""
        with sin_pendientes():
            paquete_fraccionable.dar_baja()

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.baja is True
        assert fraccionado.baja is True
        assert Producto.objects.filter(pk=paquete_fraccionable.pk).exists()
        assert Producto.objects.filter(pk=fraccionado.pk).exists()

    def test_baja_de_un_paquete_sin_fraccionado(self, paquete):
        """[CP-82]"""
        with sin_pendientes():
            paquete.dar_baja()

        paquete.refresh_from_db()
        assert paquete.baja is True

    def test_el_fraccionado_no_se_da_de_baja_por_separado(self, paquete_fraccionable, fraccionado):
        """[CP-83]"""
        with sin_pendientes():
            with pytest.raises(ValidationError):
                fraccionado.dar_baja()

        fraccionado.refresh_from_db()
        paquete_fraccionable.refresh_from_db()
        assert fraccionado.baja is False
        assert paquete_fraccionable.baja is False


# ############################################################################
# 14. VALIDACIÓN AL GUARDAR Y RESTRICCIONES DE LA BASE — D-22, D-23, D-328
# ############################################################################


class TestIntegridad:
    def test_guardar_un_dato_invalido(self, paquete):
        """[CP-84]"""
        paquete.cant_stock = Decimal("10.5")

        with pytest.raises(ValidationError) as excinfo:
            paquete.save()

        assert "cant_stock" in campos_con_error(excinfo)
        paquete.refresh_from_db()
        assert paquete.cant_stock == Decimal("40")

    @pytest.mark.parametrize(
        "campo, valor",
        [
            ("cant_stock", Decimal("-1")),
            ("precio_compra", Decimal("-1.00")),
            ("cant_paquete", Decimal("0")),
            ("cant_reposicion", 0),
            # El tope de la cantidad de reposición (D-1038).
            ("cant_reposicion", 100001),
        ],
    )
    def test_la_base_rechaza_valores_fuera_de_rango(self, paquete, campo, valor):
        """[CP-85]"""
        with pytest.raises(IntegrityError), transaction.atomic():
            escribir_sin_validar(paquete, **{campo: valor})

    def test_la_base_rechaza_codigos_repetidos(self, paquete, paquete_fraccionable):
        """[CP-86]"""
        with pytest.raises(IntegrityError), transaction.atomic():
            escribir_sin_validar(paquete_fraccionable, cod_producto=paquete.cod_producto)

    def test_la_base_rechaza_un_producto_sin_tamano(self, paquete):
        """[CP-87]"""
        with pytest.raises(IntegrityError), transaction.atomic():
            escribir_sin_validar(paquete, tamano=None)

    @pytest.mark.parametrize(
        "campo, valor",
        [
            ("tipo_medicion", "Litros"),
            ("tipo_medicion", ""),
            ("estado_stock", "Agotado"),
            ("estado_stock", ""),
            ("tipo_producto", "Granel"),
            ("tipo_producto", ""),
        ],
    )
    def test_la_base_rechaza_opciones_invalidas(self, paquete, campo, valor):
        """[CP-591] paso 1"""
        with pytest.raises(IntegrityError), transaction.atomic():
            escribir_sin_validar(paquete, **{campo: valor})

    @pytest.mark.parametrize(
        "campo, valor",
        [
            ("tipo_medicion", "Unidades"),
            ("tipo_medicion", "Peso"),
            ("estado_stock", "Sin stock"),
            ("estado_stock", "Stock bajo"),
            ("estado_stock", "Stock ideal"),
            ("tipo_producto", "Empaquetado"),
            ("tipo_producto", "Fraccionado"),
        ],
    )
    def test_la_base_acepta_cada_opcion(self, paquete, campo, valor):
        """[CP-591] paso 2"""
        escribir_sin_validar(paquete, **{campo: valor})
        paquete.refresh_from_db()
        assert getattr(paquete, campo) == valor

    @pytest.mark.parametrize("valor", ["Granel", ""])
    def test_la_base_rechaza_un_tipo_invalido_en_el_historial(self, paquete, valor):
        """[CP-591] paso 3"""
        entrada = paquete.historial.get()
        with pytest.raises(IntegrityError), transaction.atomic():
            escribir_sin_validar(entrada, tipo_producto=valor)

    @pytest.mark.parametrize("valor", ["Empaquetado", "Fraccionado"])
    def test_la_base_acepta_cada_tipo_en_el_historial(self, paquete, valor):
        """[CP-591] paso 4"""
        entrada = paquete.historial.get()
        escribir_sin_validar(entrada, tipo_producto=valor)
        entrada.refresh_from_db()
        assert entrada.tipo_producto == valor


# ############################################################################
# 15. BAJA CON DEPENDENCIAS DE OTROS MÓDULOS — CU-03, CO-05, CO-06; DEP-01 a DEP-04
# ############################################################################


class TestBajaConDependencias:
    """CU-03 paso 4 y excepción 4, CO-05, CO-06; DEP-01 a DEP-04; D-44, D-48, D-51."""

    def test_baja_rechazada_por_pedido_pendiente(self, paquete):
        """[CP-88]"""
        gerente = crear_usuario(roles=Rol.objects.filter(pk=1))
        pedido = Pedido.objects.create(
            cod_pedido="PED-00000001",
            usuario=gerente,
            proveedor=Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", ""),
            estado_pedido="Pendiente",
            fecha_hora_creacion=timezone.now(),
        )
        ItemPedido.objects.create(
            pedido=pedido, producto=paquete, cantidad=20, precio_total_compra=Decimal("20000.00")
        )
        with sin_pendientes() as simulados:
            with pytest.raises(ValidationError):
                paquete.dar_baja()

        simulados["pedidos"].assert_called_once_with(paquete)
        simulados["descuentos"].assert_not_called()
        paquete.refresh_from_db()
        assert paquete.baja is False

    def test_baja_rechazada_por_consulta_pendiente(self, paquete):
        """[CP-89]"""
        Consulta.consultar(
            crear_usuario(roles=Rol.objects.filter(pk=1)),
            [Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")],
            [(paquete, 20)],
            "Necesitamos reponer stock.",
        )
        with sin_pendientes() as simulados:
            with pytest.raises(ValidationError):
                paquete.dar_baja()

        simulados["consultas"].assert_called_once_with(paquete)
        simulados["descuentos"].assert_not_called()
        paquete.refresh_from_db()
        assert paquete.baja is False

    def test_baja_rechazada_por_reserva_pendiente_del_paquete(self, paquete):
        """[CP-90]"""
        with sin_pendientes() as simulados:
            simulados["reservas"].return_value = True

            with pytest.raises(ValidationError):
                paquete.dar_baja()

        simulados["reservas"].assert_any_call(paquete)
        simulados["descuentos"].assert_not_called()
        paquete.refresh_from_db()
        assert paquete.baja is False

    def test_baja_rechazada_por_reserva_pendiente_del_fraccionado(
        self, paquete_fraccionable, fraccionado
    ):
        """[CP-91]"""
        with sin_pendientes() as simulados:
            simulados["reservas"].side_effect = lambda producto: producto.pk == fraccionado.pk

            with pytest.raises(ValidationError):
                paquete_fraccionable.dar_baja()

        simulados["reservas"].assert_any_call(fraccionado)
        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.baja is False
        assert fraccionado.baja is False

    def test_baja_correcta_consulta_y_avisa_a_descuentos(self, paquete_fraccionable, fraccionado):
        """[CP-92]"""
        with sin_pendientes() as simulados:
            paquete_fraccionable.dar_baja()

        # A pedidos y a consultas solo se les pregunta por el empaquetado (D-51).
        simulados["pedidos"].assert_called_once_with(paquete_fraccionable)
        simulados["consultas"].assert_called_once_with(paquete_fraccionable)
        assert simulados["reservas"].call_count == 2
        simulados["reservas"].assert_any_call(paquete_fraccionable)
        simulados["reservas"].assert_any_call(fraccionado)
        assert simulados["descuentos"].call_count == 2
        simulados["descuentos"].assert_has_calls(
            [call(paquete_fraccionable), call(fraccionado)], any_order=True
        )

    @pytest.mark.parametrize("dependencia", ["pedidos", "consultas", "reservas", "descuentos"])
    def test_falla_de_un_modulo_durante_la_baja(
        self, paquete_fraccionable, fraccionado, dependencia
    ):
        """[CP-93]"""
        with sin_pendientes() as simulados:
            simulados[dependencia].side_effect = RuntimeError("Falla del módulo")

            with pytest.raises(RuntimeError):
                paquete_fraccionable.dar_baja()

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.baja is False
        assert fraccionado.baja is False

    @pytest.mark.parametrize("clase", CLASIFICACIONES)
    def test_baja_de_una_clasificacion_ya_dada_de_baja(self, clase):
        """[CP-95]"""
        clasificacion = clase.objects.create(nombre="Pinturas")
        clasificacion.dar_baja()

        with pytest.raises(ValidationError):
            clasificacion.dar_baja()


# ############################################################################
# 16. REPOSICIÓN AUTOMÁTICA — RF-03, CU-25, CU-35; DEP-05; D-41, D-48, D-180
# ############################################################################


class TestReposicionAutomatica:
    """D-70: se inicia cuando el stock de un empaquetado activo disminuye y queda bajo el
    umbral, recién al confirmarse la operación; si el aviso falla, no deshace nada."""

    @pytest.mark.parametrize("proceso", ["fraccionar", "otro_proceso"])
    def test_fraccionar_bajo_el_umbral_inicia_la_reposicion(
        self, paquete_fraccionable, django_capture_on_commit_callbacks, proceso
    ):
        """[CP-96]"""
        perez = proveedor_con(paquete_fraccionable)
        with django_capture_on_commit_callbacks(execute=True):
            if proceso == "fraccionar":
                paquete_fraccionable.fraccionar(35)  # 40 → 5, umbral 10
            else:  # por ejemplo, una venta (D-180)
                cambiar_stock(paquete_fraccionable, Decimal("5"))
            assert Consulta.objects.count() == 0  # todavía no se confirmó

        consulta = Consulta.objects.get()
        assert consulta.es_automatica is True
        assert [
            (r.proveedor, [(i.producto, i.cant_solicitada) for i in r.items.all()])
            for r in consulta.respuestas.all()
        ] == [(perez, [(paquete_fraccionable, paquete_fraccionable.cant_reposicion)])]

    @pytest.mark.parametrize("cantidad", [30, 1])  # queda en 10 (= umbral) o en 39
    def test_fraccionar_sin_quedar_bajo_el_umbral_no_la_inicia(
        self, paquete_fraccionable, django_capture_on_commit_callbacks, anuncios, cantidad
    ):
        """[CP-97]"""
        with django_capture_on_commit_callbacks(execute=True):
            paquete_fraccionable.fraccionar(cantidad)

        assert reposiciones(anuncios) == []

    @pytest.mark.parametrize(
        "operacion", ["alta", "modificar_umbral", "modificar_producto", "cambiar_formula"]
    )
    def test_operaciones_que_no_inician_la_reposicion(
        self,
        formula,
        paquete,
        datos_paquete,
        django_capture_on_commit_callbacks,
        anuncios,
        operacion,
    ):
        """[CP-98]"""
        escribir_sin_validar(paquete, cant_stock=Decimal("5"))  # ya bajo el umbral (10)
        paquete.refresh_from_db()
        with django_capture_on_commit_callbacks(execute=True):
            if operacion == "alta":  # stock 5 < umbral 10
                ProductoEmpaquetado.crear(
                    **dict(datos_paquete, cod_producto="TOR002", cant_stock=Decimal("5"))
                )
            elif operacion == "modificar_umbral":  # stock 5 < umbral 50
                paquete.modificar_umbral(50)
            elif operacion == "modificar_producto":  # cambia el nombre, no el stock
                paquete.modificar(**datos_modificacion(paquete, nombre="Tornillos 6x40"))
            else:  # cambia el precio, no el stock
                formula.modificar(10, 40)

        assert reposiciones(anuncios) == []

    def test_falla_de_la_reposicion_no_deshace_el_fraccionamiento(
        self, paquete_fraccionable, fraccionado, django_capture_on_commit_callbacks
    ):
        """[CP-99]"""
        with patch(REPOSICION, side_effect=RuntimeError("Falla del módulo")) as reposicion:
            with django_capture_on_commit_callbacks(execute=True):
                paquete_fraccionable.fraccionar(35)  # el error no llega a quien fracciona

        reposicion.assert_called_once()
        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.cant_stock == Decimal("5")
        assert fraccionado.cant_stock == Decimal("3500")

    def test_si_la_operacion_falla_no_se_inicia_la_reposicion(
        self, paquete_expirable, django_capture_on_commit_callbacks, anuncios
    ):
        """[CP-125]"""
        paquete_expirable.cargar_lotes([(Decimal("40"), timezone.localdate() + timedelta(days=60))])
        with patch(AVISO_A_DESCUENTOS, side_effect=RuntimeError("Falla del módulo")):
            with django_capture_on_commit_callbacks(execute=True):
                with pytest.raises(RuntimeError):
                    paquete_expirable.fraccionar(35)  # quedaría en 5 < 10, pero se deshace

        assert reposiciones(anuncios) == []


# ############################################################################
# 18. LOTES AL CAMBIAR EL STOCK — CU-91, RNF-07; DEP-11; D-48, D-180, D-234, D-716
# ############################################################################


@pytest.fixture
def datos_expirable(datos_paquete):
    """Datos de un empaquetado expirable y fraccionable."""
    return dict(datos_paquete, es_expirable=True, es_fraccionable=True, cod_fraccionable="TOR001F")


@pytest.fixture
def paquete_expirable(datos_expirable):
    """
    Empaquetado expirable y fraccionable, sin descuento por expiración: el alta
    del producto no pide el descuento (lo pide la pantalla del alta, D-216).
    """
    return ProductoEmpaquetado.crear(**datos_expirable)


class TestCargaDeLotes:
    """
    D-77: una disminución de stock de un expirable descuenta de sus lotes; un
    aumento deja las unidades nuevas por cargar. Los lotes son del producto,
    tenga o no descuento (D-710, D-716).
    """

    @pytest.fixture
    def con_lotes(self, paquete_expirable):
        """TOR001 (stock 40) con un lote de 40 y TOR001F (stock 10) con un lote de 10."""
        vence = timezone.localdate() + timedelta(days=60)
        paquete_expirable.cargar_lotes([(Decimal("40"), vence)])
        fraccionado = paquete_expirable.producto_fraccionado
        escribir_sin_validar(fraccionado, cant_stock=Decimal("10"))
        fraccionado.refresh_from_db()
        fraccionado.cargar_lotes([(Decimal("10"), vence)])
        return paquete_expirable, fraccionado, vence

    @pytest.mark.parametrize("producto", ["paquete", "fraccionado"])
    def test_aumento_de_stock_deja_unidades_por_cargar(self, con_lotes, producto):
        """[CP-103]"""
        paquete, fraccionado, vence = con_lotes
        objetivo = paquete if producto == "paquete" else fraccionado
        anterior = objetivo.cant_stock

        cambiar_stock(objetivo, anterior + 20)  # un proceso suma 20 unidades

        objetivo.refresh_from_db()
        assert objetivo.cant_stock == anterior + 20  # el aumento se completa
        assert lotes_del_producto(objetivo) == [(anterior, vence)]
        assert objetivo.unidades_por_cargar() == Decimal("20")  # quedan por cargar

    @pytest.mark.parametrize("descuento", ["sin_descuento", "dado_de_baja"])
    def test_disminucion_de_stock_descuenta_de_los_lotes(self, con_lotes, descuento):
        """[CP-104]"""
        paquete, fraccionado, vence = con_lotes
        if descuento == "dado_de_baja":
            # Un descuento por expiración dado de baja no congela los lotes.
            for producto in (paquete, fraccionado):
                DescPorExpiracion.crear("Vto", 25, 10, producto).dar_baja()

        cambiar_stock(paquete, Decimal("25"))  # 40 → 25: se descuenta la diferencia
        cambiar_stock(fraccionado, Decimal("4"))  # 10 → 4

        assert lotes_del_producto(paquete) == [(Decimal("25"), vence)]
        assert lotes_del_producto(fraccionado) == [(Decimal("4"), vence)]

    @pytest.mark.parametrize(
        "situacion", ["sin_cambio_de_stock", "no_expirable", "alta", "fraccionar"]
    )
    def test_operaciones_que_no_ajustan_lotes(self, con_lotes, datos_expirable, situacion):
        """[CP-105]"""
        paquete, _, vence = con_lotes
        if situacion == "sin_cambio_de_stock":
            paquete.modificar(**datos_modificacion(paquete, nombre="Caja de tornillos x100"))
            assert lotes_del_producto(paquete) == [(Decimal("40"), vence)]
        elif situacion == "no_expirable":
            no_expirable = ProductoEmpaquetado.crear(
                **dict(
                    datos_expirable,
                    cod_producto="CLV001",
                    es_expirable=False,
                    es_fraccionable=False,
                    cod_fraccionable=None,
                )
            )
            cambiar_stock(no_expirable, Decimal("60"))
            assert lotes_del_producto(no_expirable) == []
        elif situacion == "alta":
            nuevo = ProductoEmpaquetado.crear(
                **dict(datos_expirable, cod_producto="TOR002", cod_fraccionable="TOR002F")
            )
            assert lotes_del_producto(nuevo) == []
            assert nuevo.unidades_por_cargar() == Decimal("40")
        else:
            paquete.fraccionar(2)  # los descuenta una sola vez
            assert lotes_del_producto(paquete) == [(Decimal("38"), vence)]

    @pytest.mark.parametrize("producto", ["paquete", "fraccionado"])
    def test_falla_del_aviso_deshace_el_cambio_de_stock(self, con_lotes, producto):
        """[CP-126]"""
        paquete, fraccionado, vence = con_lotes
        objetivo, anterior, nuevo = (
            (paquete, Decimal("40"), Decimal("20"))
            if producto == "paquete"
            else (fraccionado, Decimal("10"), Decimal("4"))
        )

        with patch(AVISO_A_DESCUENTOS, side_effect=RuntimeError("Falla del módulo")):
            with pytest.raises(RuntimeError):
                cambiar_stock(objetivo, nuevo)

        assert Producto.objects.get(pk=objetivo.pk).cant_stock == anterior
        assert lotes_del_producto(objetivo) == [(anterior, vence)]


# ############################################################################
# 19. INTEGRACIÓN CON OTROS MÓDULOS (omitidas hasta implementarlos) — D-52
# ############################################################################
#
# Sin simuladores: usan los módulos reales. Se quita la marca "skip" cuando se
# implementa el módulo correspondiente y se completa la preparación indicada.


class TestIntegracionConOtrosModulos:
    def test_baja_con_pedido_pendiente(self, paquete):
        """[CP-106]"""
        from apps.pedidos.models import ItemPedido, Pedido

        # Preparación: un pedido pendiente con el paquete, guardado directamente en
        # la base (su creación, con el correo al proveedor, es del paso 3 de
        # pedidos; D-998).
        proveedor = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
        pedido = Pedido.objects.create(
            cod_pedido="PED-00000001",
            usuario=crear_usuario(roles=Rol.objects.filter(pk=1)),
            proveedor=proveedor,
            estado_pedido="Pendiente",
            fecha_hora_creacion=timezone.now(),
        )
        ItemPedido.objects.create(
            pedido=pedido, producto=paquete, cantidad=20, precio_total_compra=Decimal("20000.00")
        )

        with pytest.raises(ValidationError) as error:
            paquete.dar_baja()

        assert error.value.messages == [
            "No se puede dar de baja: el producto está en un pedido pendiente."
        ]
        assert Producto.objects.get(pk=paquete.pk).baja is False

    def test_baja_con_consulta_pendiente(self, paquete):
        """[CP-107]"""
        # Preparación: una consulta de disponibilidad pendiente con el paquete,
        # registrada con su operación (CU-32). Sus correos salen después de
        # guardarla, en segundo plano: la prueba no los necesita.
        proveedor = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
        Consulta.consultar(
            crear_usuario(roles=Rol.objects.filter(pk=1)),
            [proveedor],
            [(paquete, 20)],
            "Necesitamos reponer stock.",
        )
        with pytest.raises(ValidationError):
            paquete.dar_baja()
        assert Producto.objects.get(pk=paquete.pk).baja is False

    def test_baja_con_reserva_pendiente(self, paquete):
        """[CP-108]"""
        # La reserva se crea directamente en la base: todavía no hay una operación
        # que cree reservas (CU-79). Pedidos y proveedores son los reales (D-1043).
        cliente = Cliente.objects.create(
            nombre_cliente="Juan",
            apellido_cliente="Pérez",
            dni_cliente="30111222",
            correo_cliente="juan.perez@correo.com",
            telefono_cliente="3794111222",
            baja=False,
        )
        reserva = Reserva.objects.create(
            cod_reserva="RVA-00000001",
            cliente=cliente,
            fecha_hora_reservado=timezone.now(),
            subtotal=Decimal("2240.00"),
            descuento_total=Decimal("0.00"),
            precio_total=Decimal("2240.00"),
            estado="Pendiente",
        )
        ItemReserva.objects.create(
            reserva=reserva,
            producto=paquete,
            cantidad=Decimal("1"),
            precio_unit=Decimal("2240.00"),
            porcentaje_desc=0,
            sub_total=Decimal("2240.00"),
            descuento_monto=Decimal("0.00"),
            precio_total=Decimal("2240.00"),
            nombre_producto=paquete.nombre,
            cod_producto=paquete.cod_producto,
            tipo_producto=paquete.tipo_producto,
        )

        with pytest.raises(ValidationError):
            paquete.dar_baja()

        paquete.refresh_from_db()
        assert paquete.baja is False

    def test_baja_da_de_baja_su_descuento_por_expiracion(self, paquete_expirable):
        """[CP-109]"""
        plazo = DescPorPlazo.crear([paquete_expirable], "Verano", 20, 1, 1, 31, 3)
        expiracion = DescPorExpiracion.crear("Vencimiento", 25, 10, paquete_expirable)

        with patch(RESERVA_PENDIENTE, return_value=False):
            paquete_expirable.dar_baja()

        # Su descuento por expiración queda dado de baja (CU-93); el descuento por plazo
        # conserva al producto, que ya no recibe el descuento (D-169).
        expiracion.refresh_from_db()
        plazo.refresh_from_db()
        assert expiracion.baja is True
        assert plazo.baja is False
        assert {p.pk for p in plazo.productos.all()} == {paquete_expirable.pk}

    def test_fraccionar_bajo_el_umbral_inicia_una_consulta(
        self, paquete_fraccionable, django_capture_on_commit_callbacks
    ):
        """[CP-110]"""
        from apps.proveedores.models import CatalogoPrecios, ItemConsulta

        perez = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
        CatalogoPrecios.objects.create(proveedor=perez).items.create(
            cod_prod_prov="LT-02",
            nombre_producto="Caja de clavos 2 pulgadas",
            cod_producto=paquete_fraccionable.cod_producto,
            precio_compra=Decimal("1200.00"),
        )

        with django_capture_on_commit_callbacks(execute=True):
            paquete_fraccionable.descontar_stock(35)

        # Una consulta automática pendiente, a Pérez, por su cantidad de reposición.
        consulta = Consulta.objects.get()
        assert (consulta.es_automatica, consulta.estado) == (True, "Pendiente")
        assert list(
            ItemConsulta.objects.values_list(
                "respuesta__proveedor__nombre_proveedor",
                "producto__cod_producto",
                "cant_solicitada",
            )
        ) == [("Distribuidora Pérez S.R.L.", "CLV001", 20)]

    def test_llegada_de_un_pedido_abre_la_carga_de_lotes(self, paquete_expirable):
        """[CP-112]"""
        from django.test import Client
        from django.urls import reverse

        from apps.pedidos.models import ItemPedido, Pedido

        # Preparación: el paquete (stock 40) tiene sus lotes, y hay un pedido
        # pendiente que lo incluye, guardado directamente en la base (D-998).
        vence = timezone.localdate() + timedelta(days=60)
        paquete_expirable.cargar_lotes([(Decimal("40"), vence)])
        gerente = crear_usuario(roles=Rol.objects.filter(pk=1))
        pedido = Pedido.objects.create(
            cod_pedido="PED-00000001",
            usuario=gerente,
            proveedor=Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", ""),
            estado_pedido="Pendiente",
            fecha_hora_creacion=timezone.now(),
        )
        ItemPedido.objects.create(
            pedido=pedido,
            producto=paquete_expirable,
            cantidad=20,
            precio_total_compra=Decimal("20000.00"),
        )
        navegador = Client()
        navegador.force_login(gerente)

        # Se confirma la llegada del pedido (CU-103).
        respuesta = navegador.post(
            reverse("pedidos:aplicar_llegada", args=[pedido.pk]), HTTP_HX_REQUEST="true"
        )

        # El stock aumenta y la respuesta lleva a la carga de lotes del paquete,
        # que no se puede cerrar (sin la X ni "Cancelar").
        paquete_expirable.refresh_from_db()
        assert paquete_expirable.cant_stock == 60
        carga = reverse("inventario:cargar_lotes", args=[paquete_expirable.pk])
        assert respuesta.status_code == 302 and respuesta.url == carga
        ventana = navegador.get(carga, HTTP_HX_REQUEST="true").content.decode()
        assert 'onclick="cerrarModal()"' not in ventana

        # Al confirmar la carga, se vuelve a la pantalla de pedidos (se recarga).
        navegador.post(
            reverse("inventario:agregar_lote", args=[paquete_expirable.pk]),
            {"cantidad": "20", "fecha": vence.isoformat()},
            HTTP_HX_REQUEST="true",
        )
        respuesta = navegador.post(
            reverse("inventario:aplicar_lotes", args=[paquete_expirable.pk]),
            HTTP_HX_REQUEST="true",
        )
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert sum(lote.cant_unidades for lote in paquete_expirable.lotes.all()) == 60

    @pytest.mark.parametrize(
        "desc_paquete, desc_fraccionado",
        [(True, True), (True, False), (False, True), (False, False)],
    )
    def test_fraccionar_con_los_descuentos_reales(
        self, paquete_expirable, desc_paquete, desc_fraccionado
    ):
        """[CP-124]"""
        hoy = timezone.localdate()
        paquete_expirable.cargar_lotes(
            [(Decimal("1"), hoy + timedelta(days=20)), (Decimal("39"), hoy + timedelta(days=60))]
        )
        if desc_paquete:
            DescPorExpiracion.crear("Vto paquete", 25, 10, paquete_expirable)
        if desc_fraccionado:
            DescPorExpiracion.crear("Vto suelto", 30, 5, paquete_expirable.producto_fraccionado)

        _, _, propuesta = paquete_expirable.fraccionar(2)

        # Se descontaron 2 paquetes desde el lote que vence primero (D-71).
        assert lotes_del_producto(paquete_expirable) == [(Decimal("38"), hoy + timedelta(days=60))]
        assert propuesta == [
            (hoy + timedelta(days=20), Decimal("100")),
            (hoy + timedelta(days=60), Decimal("100")),
        ]

    def test_disminucion_de_stock_descuenta_de_los_lotes(self, paquete_expirable):
        """[CP-127]"""
        hoy = timezone.localdate()
        paquete_expirable.cargar_lotes(
            [(Decimal("10"), hoy + timedelta(days=20)), (Decimal("30"), hoy + timedelta(days=60))]
        )

        cambiar_stock(paquete_expirable, Decimal("20"))  # por ejemplo, una venta de 20

        # Se descontaron 20 unidades de los lotes, desde el que vence primero (D-77).
        assert lotes_del_producto(paquete_expirable) == [(Decimal("20"), hoy + timedelta(days=60))]


# ############################################################################
# 21. FRACCIONAMIENTOS SIMULTÁNEOS CON VENTAS — CU-25, CO-29, CU-76; D-341
# ############################################################################


def stock_en_la_base(producto):
    """El stock del producto, leído de la base."""
    return Producto.objects.get(pk=producto.pk).cant_stock


def vender(cajero, cargas):
    """Arma la venta de hoy con lo cargado y devuelve la operación que la registra."""
    _, items = Venta.armar(cargas)
    return lambda: Venta.registrar(cajero, items, "Efectivo", None)


@pytest.mark.django_db(transaction=True)
class TestFraccionamientosConVentas:
    """
    La venta, el fraccionamiento, los lotes y la reposición automática son
    reales (D-1043).
    """

    @pytest.fixture
    def cajero(self, db):
        return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")

    @pytest.fixture
    def bolsa(self, datos_paquete):
        """
        CEM001, bolsa de cemento de 25 kg expirable y fraccionable: precio de
        compra 5000 → venta 11200,00; su fraccionado vale 448,00 el kilo. Se
        dan de alta 12 bolsas y se fraccionan 2: quedan 10 y CEM001F con 50 kg.
        Se devuelve leída de la base, con su fraccionado.
        """
        paquete = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                tipo_medicion="Peso",
                precio_compra=Decimal("5000.00"),
                cant_paquete=Decimal("25"),
                es_fraccionable=True,
                es_expirable=True,
                cod_fraccionable="CEM001F",
                cant_stock=Decimal("12"),
                umbral_minimo=5,
            )
        )
        paquete.fraccionar(2)
        leida = ProductoEmpaquetado.objects.get(pk=paquete.pk)
        assert leida.producto_fraccionado.cant_stock == Decimal("50")
        return leida

    def test_el_fraccionamiento_espera_a_la_venta_de_la_bolsa(self, bolsa, cajero):
        """[CP-632]"""
        hoy = timezone.localdate()
        descuento = DescPorExpiracion.crear("Vencimiento cemento", 20, 10, bolsa)
        descuento.producto.cargar_lotes(
            [(Decimal("4"), hoy + timedelta(days=60)), (Decimal("6"), hoy + timedelta(days=90))]
        )
        registrar = vender(cajero, [("CEM001", Decimal("1"))])

        with transaction.atomic():
            registrar()
            hilo, fraccionamiento = en_otra_conexion(lambda: bolsa.fraccionar(2))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in fraccionamiento
        assert stock_en_la_base(bolsa) == Decimal("7")
        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.producto.lotes.all()
        ] == [
            (Decimal("1"), hoy + timedelta(days=60)),
            (Decimal("6"), hoy + timedelta(days=90)),
        ]
        assert stock_en_la_base(bolsa.producto_fraccionado) == Decimal("100")

    def test_el_fraccionamiento_espera_a_la_venta_del_fraccionado(self, bolsa, cajero):
        """[CP-633]"""
        registrar = vender(cajero, [("CEM001F", Decimal("5"))])

        with transaction.atomic():
            registrar()
            hilo, fraccionamiento = en_otra_conexion(lambda: bolsa.fraccionar(2))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in fraccionamiento
        assert stock_en_la_base(bolsa.producto_fraccionado) == Decimal("95")
        assert stock_en_la_base(bolsa) == Decimal("8")

    def test_el_fraccionamiento_se_rechaza_si_la_venta_dejo_menos_stock(self, bolsa, cajero):
        """[CP-634]"""
        bolsa.fraccionar(8)
        bolsa = ProductoEmpaquetado.objects.get(pk=bolsa.pk)
        assert (bolsa.cant_stock, bolsa.producto_fraccionado.cant_stock) == (
            Decimal("2"),
            Decimal("250"),
        )
        registrar = vender(cajero, [("CEM001", Decimal("1"))])

        with transaction.atomic():
            registrar()
            hilo, fraccionamiento = en_otra_conexion(lambda: bolsa.fraccionar(2))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(fraccionamiento.get("error"), ValidationError)
        assert set(fraccionamiento["error"].message_dict) == {"cantidad_a_fraccionar"}
        assert Venta.objects.count() == 1
        assert stock_en_la_base(bolsa) == Decimal("1")
        assert stock_en_la_base(bolsa.producto_fraccionado) == Decimal("250")

    def test_la_venta_espera_al_fraccionamiento(self, bolsa, cajero):
        """[CP-635]"""
        registrar = vender(cajero, [("CEM001", Decimal("1"))])

        with transaction.atomic():
            bolsa.fraccionar(2)
            hilo, venta = en_otra_conexion(registrar)
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in venta
        assert stock_en_la_base(bolsa) == Decimal("7")
        assert stock_en_la_base(bolsa.producto_fraccionado) == Decimal("100")

    def test_el_fraccionamiento_usa_el_stock_de_la_base(self, bolsa, cajero):
        """[CP-636]"""
        assert (bolsa.cant_stock, bolsa.producto_fraccionado.cant_stock) == (
            Decimal("10"),
            Decimal("50"),
        )
        vender(cajero, [("CEM001", Decimal("1")), ("CEM001F", Decimal("5"))])()

        bolsa.fraccionar(2)

        assert stock_en_la_base(bolsa) == Decimal("7")
        assert stock_en_la_base(bolsa.producto_fraccionado) == Decimal("95")


# ############################################################################
# 22. COBROS PENDIENTES DE VENTAS — CU-03, CU-25, DEP-03b; D-371, D-372, D-374
# ############################################################################


class CobrosPendientes:
    """
    Productos comunes a la sección 22. Ventas, descuentos, pedidos,
    proveedores y la reposición automática son los reales (D-1043).
    """

    @pytest.fixture(autouse=True)
    def reloj(self):
        with freeze_time("2026-10-27 13:30:00") as congelado:  # 10:30 en la hora local
            yield congelado

    @pytest.fixture
    def cajero(self, db):
        return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")

    @pytest.fixture
    def tornillo(self, datos_paquete):
        """TOR001, por unidades, stock 40."""
        return ProductoEmpaquetado.crear(**datos_paquete)

    @pytest.fixture
    def bolsa(self, datos_paquete):
        """CEM001, bolsa de 25 kg con 12 en stock: se fraccionan 2 (quedan 10; CEM001F, 50 kg)."""
        paquete = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                tipo_medicion="Peso",
                cant_paquete=Decimal("25"),
                es_fraccionable=True,
                cod_fraccionable="CEM001F",
                cant_stock=Decimal("12"),
                umbral_minimo=5,
            )
        )
        paquete.fraccionar(2)
        return ProductoEmpaquetado.objects.get(pk=paquete.pk)


class TestCobrosPendientes(CobrosPendientes):
    def test_baja_rechazada_por_un_cobro_pendiente(self, cajero, tornillo, bolsa):
        """[CP-734]"""
        de_tornillo = OrdenPago.crear(cajero, [("TOR001", Decimal("2"))], "")
        de_fraccionado = OrdenPago.crear(cajero, [("CEM001F", Decimal("2.5"))], "")

        for producto in (tornillo, bolsa):
            with pytest.raises(ValidationError) as error:
                ProductoEmpaquetado.objects.get(pk=producto.pk).dar_baja()
            assert error.value.messages == [
                "No se puede dar de baja: el producto está en un cobro pendiente."
            ]
            assert Producto.objects.get(pk=producto.pk).baja is False

        de_tornillo.terminar("Cancelada")
        de_fraccionado.terminar("Cancelada")
        for producto in (tornillo, bolsa):
            ProductoEmpaquetado.objects.get(pk=producto.pk).dar_baja()

        assert set(Producto.objects.filter(baja=True).values_list("cod_producto", flat=True)) == {
            "TOR001",
            "CEM001",
            "CEM001F",
        }

    def test_fraccionar_vence_primero_las_ordenes(self, reloj, cajero, bolsa):
        """[CP-736]"""
        orden = OrdenPago.crear(cajero, [("CEM001", Decimal("10"))], "")
        assert stock_en_la_base(bolsa) == 0
        reloj.move_to("2026-10-27 13:36:00")

        ProductoEmpaquetado.objects.get(pk=bolsa.pk).fraccionar(1)

        assert OrdenPago.objects.get(pk=orden.pk).estado == "Vencida"
        assert stock_en_la_base(bolsa) == 9
        assert stock_en_la_base(bolsa.producto_fraccionado) == 75

    def test_dar_de_baja_vence_primero_las_ordenes(self, reloj, cajero, tornillo):
        """[CP-736]"""
        orden = OrdenPago.crear(cajero, [("TOR001", Decimal("2"))], "")
        reloj.move_to("2026-10-27 13:36:00")

        ProductoEmpaquetado.objects.get(pk=tornillo.pk).dar_baja()

        assert OrdenPago.objects.get(pk=orden.pk).estado == "Vencida"
        leido = Producto.objects.get(pk=tornillo.pk)
        assert (leido.cant_stock, leido.baja) == (40, True)


@pytest.mark.django_db(transaction=True)
class TestBajaYOrdenSimultaneas(CobrosPendientes):
    def test_la_baja_espera_a_la_orden(self, cajero, tornillo):
        """[CP-735]"""
        with transaction.atomic():
            OrdenPago.crear(cajero, [("TOR001", Decimal("2"))], "")
            hilo, baja = en_otra_conexion(
                lambda: ProductoEmpaquetado.objects.get(pk=tornillo.pk).dar_baja()
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(baja.get("error"), ValidationError)
        assert baja["error"].messages == [
            "No se puede dar de baja: el producto está en un cobro pendiente."
        ]
        leido = Producto.objects.get(pk=tornillo.pk)
        assert (leido.baja, leido.cant_stock) == (False, 38)

    def test_la_orden_espera_a_la_baja(self, cajero, tornillo):
        """[CP-735]"""
        with transaction.atomic():
            ProductoEmpaquetado.objects.get(pk=tornillo.pk).dar_baja()
            hilo, orden = en_otra_conexion(
                lambda: OrdenPago.crear(cajero, [("TOR001", Decimal("2"))], "")
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(orden.get("error"), ValidationError)
        assert orden["error"].message_dict == {"TOR001": ["El producto no fue encontrado."]}
        assert not OrdenPago.objects.exists()
        leido = Producto.objects.get(pk=tornillo.pk)
        assert (leido.baja, leido.cant_stock) == (True, 40)


# ############################################################################
# 23. MODIFICACIONES SIMULTÁNEAS CON OTRAS OPERACIONES — CU-02, CU-05, CU-23,
#     CU-24, CU-26; D-530, D-531, D-532, D-534
# ############################################################################

NO_SE_PUEDE_MODIFICAR = "No se puede modificar: el producto está dado de baja."


def lotes_de(descuento):
    """Los lotes del descuento, como (cantidad, días hasta su vencimiento)."""
    hoy = timezone.localdate()
    return [
        (lote.cant_unidades, (lote.fecha_expiracion - hoy).days)
        for lote in descuento.producto.lotes.order_by("fecha_expiracion")
    ]


def leido(producto):
    """El producto (empaquetado o fraccionado) leído de la base."""
    return type(producto).objects.get(pk=producto.pk)


class ModificacionesSimultaneas:
    """
    La bolsa CEM001 y su fraccionado de la sección 21, con el descuento por
    expiración y sus lotes. Ventas, descuentos, pedidos, proveedores y la
    reposición automática son los reales (D-534, D-1043).
    """

    @pytest.fixture
    def cajero(self, db):
        return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")

    @pytest.fixture
    def bolsa(self, datos_paquete):
        """
        CEM001, 25 kg, expirable y fraccionable: compra 5000 → venta 11200,00;
        CEM001F, 448,00 el kilo. Stock 10 y 50 kg. Descuento "Vencimiento
        cemento" con lotes de 4 (vencen en 60 días) y 6 (en 90).
        """
        paquete = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                tipo_medicion="Peso",
                precio_compra=Decimal("5000.00"),
                cant_paquete=Decimal("25"),
                es_fraccionable=True,
                es_expirable=True,
                cod_fraccionable="CEM001F",
                cant_stock=Decimal("12"),
                umbral_minimo=5,
            )
        )
        paquete.fraccionar(2)
        hoy = timezone.localdate()
        descuento = DescPorExpiracion.crear("Vencimiento cemento", 20, 10, leido(paquete))
        descuento.producto.cargar_lotes(
            [(Decimal("4"), hoy + timedelta(days=60)), (Decimal("6"), hoy + timedelta(days=90))]
        )
        bolsa = leido(paquete)
        assert (bolsa.cant_stock, bolsa.producto_fraccionado.cant_stock) == (10, 50)
        return bolsa

    @pytest.fixture
    def descuento(self, bolsa):
        return DescPorExpiracion.objects.get(nombre_desc="Vencimiento cemento")


class TestModificacionesConElStockDeLaBase(ModificacionesSimultaneas):
    def test_la_modificacion_usa_el_stock_de_la_base(self, cajero, bolsa, descuento):
        """[CP-1020]"""
        vender(cajero, [("CEM001", Decimal("1"))])()

        bolsa.modificar(
            **datos_modificacion(
                bolsa,
                nombre="Bolsa de cemento portland 25 kg",
                precio_compra=Decimal("6000.00"),
            )
        )

        en_la_base = leido(bolsa)
        assert (
            en_la_base.nombre,
            en_la_base.precio_compra,
            en_la_base.precio_venta,
            en_la_base.cant_stock,
        ) == ("Bolsa de cemento portland 25 kg", Decimal("6000.00"), Decimal("13440.00"), 9)
        assert lotes_de(descuento) == [(Decimal("3"), 60), (Decimal("6"), 90)]
        fraccionado = leido(bolsa.producto_fraccionado)
        assert (fraccionado.precio_venta, fraccionado.cant_stock) == (Decimal("537.60"), 50)

    def test_modificar_un_empaquetado_dado_de_baja_mientras_tanto(self, bolsa):
        """[CP-1023]"""
        entradas = bolsa.historial.count()
        leido(bolsa).dar_baja()  # otro usuario lo da de baja

        with pytest.raises(ValidationError) as error:
            bolsa.modificar(**datos_modificacion(bolsa, nombre="Bolsa de cemento portland 25 kg"))

        assert error.value.messages == [NO_SE_PUEDE_MODIFICAR]
        en_la_base = leido(bolsa)
        assert (en_la_base.baja, en_la_base.nombre, en_la_base.cant_stock) == (
            True,
            "Bolsa de cemento 25 kg",
            10,
        )
        assert leido(bolsa.producto_fraccionado).baja is True
        assert (bolsa.baja, bolsa.nombre) == (True, "Bolsa de cemento 25 kg")
        assert bolsa.historial.count() == entradas

    def test_el_umbral_usa_el_stock_de_la_base(self, cajero, bolsa, descuento):
        """[CP-1024]"""
        vender(cajero, [("CEM001", Decimal("1"))])()

        devuelto = bolsa.modificar_umbral(12)

        assert (devuelto.cant_stock, devuelto.umbral_minimo, devuelto.estado_stock) == (
            9,
            12,
            STOCK_BAJO,
        )
        en_la_base = leido(bolsa)
        assert (en_la_base.cant_stock, en_la_base.umbral_minimo, en_la_base.estado_stock) == (
            9,
            12,
            STOCK_BAJO,
        )
        assert sum(cantidad for cantidad, _ in lotes_de(descuento)) == 9

    def test_el_umbral_de_un_producto_dado_de_baja_mientras_tanto(self, bolsa):
        """[CP-1024]"""
        leido(bolsa).dar_baja()  # otro usuario lo da de baja

        with pytest.raises(ValidationError) as error:
            bolsa.modificar_umbral(12)

        assert error.value.messages == [NO_SE_PUEDE_MODIFICAR]
        en_la_base = leido(bolsa)
        assert (en_la_base.baja, en_la_base.umbral_minimo, en_la_base.cant_stock) == (True, 5, 10)

    def test_el_fraccionado_usa_el_stock_de_la_base(self, cajero, bolsa):
        """[CP-1025]"""
        fraccionado = leido(bolsa.producto_fraccionado)
        vender(cajero, [("CEM001F", Decimal("5"))])()

        fraccionado.modificar("Cemento suelto")

        en_la_base = leido(fraccionado)
        assert (en_la_base.nombre, en_la_base.cant_stock) == ("Cemento suelto", 45)

    def test_el_fraccionado_dado_de_baja_mientras_tanto(self, bolsa):
        """[CP-1025]"""
        fraccionado = leido(bolsa.producto_fraccionado)
        leido(bolsa).dar_baja()  # otro usuario da de baja la bolsa, con su fraccionado

        with pytest.raises(ValidationError) as error:
            fraccionado.modificar("Cemento suelto")

        assert error.value.messages == [NO_SE_PUEDE_MODIFICAR]
        en_la_base = leido(fraccionado)
        assert (en_la_base.baja, en_la_base.nombre, en_la_base.cant_stock) == (
            True,
            "Bolsa de cemento 25 kg - a granel",
            50,
        )


class TestModificacionConUnaOrdenVencida(ModificacionesSimultaneas):
    @pytest.fixture(autouse=True)
    def reloj(self):
        with freeze_time("2026-11-10 13:30:00") as congelado:  # 10:30 en la hora local
            yield congelado

    def test_la_modificacion_no_descuenta_lotes_si_el_stock_subio(
        self, reloj, cajero, bolsa, descuento
    ):
        """[CP-1021]"""
        orden = OrdenPago.crear(cajero, [("CEM001", Decimal("2"))], "")
        assert lotes_de(descuento) == [(Decimal("2"), 60), (Decimal("6"), 90)]
        antes = leido(bolsa)
        assert antes.cant_stock == 8
        reloj.move_to("2026-11-10 13:36:00")

        OrdenPago.vencer_pendientes()
        assert OrdenPago.objects.get(pk=orden.pk).estado == "Vencida"
        assert leido(bolsa).cant_stock == 10
        assert lotes_de(descuento) == [(Decimal("4"), 60), (Decimal("6"), 90)]

        antes.modificar(**datos_modificacion(antes, nombre="Bolsa de cemento portland 25 kg"))

        en_la_base = leido(bolsa)
        assert (en_la_base.nombre, en_la_base.cant_stock) == (
            "Bolsa de cemento portland 25 kg",
            10,
        )
        assert lotes_de(descuento) == [(Decimal("4"), 60), (Decimal("6"), 90)]


@pytest.mark.django_db(transaction=True)
class TestModificacionesQueSeEsperan(ModificacionesSimultaneas):
    # Un dato que la venta no muestra: si cambiara el nombre o el precio, la
    # venta se rechazaría por haber cambiado desde que se mostró.
    REPOSICION = 30

    def comprobar(self, bolsa, descuento):
        en_la_base = leido(bolsa)
        assert (en_la_base.cant_reposicion, en_la_base.cant_stock) == (self.REPOSICION, 9)
        assert lotes_de(descuento) == [(Decimal("3"), 60), (Decimal("6"), 90)]

    def test_la_modificacion_espera_a_la_venta(self, cajero, bolsa, descuento):
        """[CP-1022]"""
        registrar = vender(cajero, [("CEM001", Decimal("1"))])

        with transaction.atomic():
            registrar()
            hilo, modificacion = en_otra_conexion(
                lambda: bolsa.modificar(
                    **datos_modificacion(bolsa, cant_reposicion=self.REPOSICION)
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in modificacion
        self.comprobar(bolsa, descuento)

    def test_la_venta_espera_a_la_modificacion(self, cajero, bolsa, descuento):
        """[CP-1022]"""
        registrar = vender(cajero, [("CEM001", Decimal("1"))])

        with transaction.atomic():
            bolsa.modificar(**datos_modificacion(bolsa, cant_reposicion=self.REPOSICION))
            hilo, venta = en_otra_conexion(registrar)
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in venta
        self.comprobar(bolsa, descuento)

    def test_el_umbral_espera_a_la_venta(self, cajero, bolsa):
        """[CP-1024]"""
        registrar = vender(cajero, [("CEM001", Decimal("1"))])

        with transaction.atomic():
            registrar()
            hilo, umbral = en_otra_conexion(lambda: bolsa.modificar_umbral(12))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in umbral
        en_la_base = leido(bolsa)
        assert (en_la_base.cant_stock, en_la_base.umbral_minimo, en_la_base.estado_stock) == (
            9,
            12,
            STOCK_BAJO,
        )

    def test_el_fraccionado_espera_a_la_venta(self, cajero, bolsa):
        """[CP-1025]"""
        fraccionado = leido(bolsa.producto_fraccionado)
        registrar = vender(cajero, [("CEM001F", Decimal("5"))])

        with transaction.atomic():
            registrar()
            hilo, modificacion = en_otra_conexion(lambda: fraccionado.modificar("Cemento suelto"))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in modificacion
        en_la_base = leido(fraccionado)
        assert (en_la_base.nombre, en_la_base.cant_stock) == ("Cemento suelto", 45)

    def test_la_formula_espera_a_la_venta(self, cajero, bolsa, descuento):
        """[CP-1026]"""
        registrar = vender(cajero, [("CEM001", Decimal("1"))])

        with transaction.atomic():
            registrar()
            hilo, formula = en_otra_conexion(
                lambda: FormulaCalculo.obtener_formula().modificar(10, 40)
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in formula
        en_la_base = leido(bolsa)
        assert (en_la_base.precio_venta, en_la_base.cant_stock) == (Decimal("7500.00"), 9)
        assert sum(cantidad for cantidad, _ in lotes_de(descuento)) == 9
        fraccionado = leido(bolsa.producto_fraccionado)
        assert (fraccionado.precio_venta, fraccionado.cant_stock) == (Decimal("300.00"), 50)

    def test_la_formula_espera_a_la_baja(self, bolsa):
        """[CP-1026]"""
        with transaction.atomic():
            leido(bolsa).dar_baja()
            hilo, formula = en_otra_conexion(
                lambda: FormulaCalculo.obtener_formula().modificar(10, 40)
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in formula
        vigente = FormulaCalculo.obtener_formula()
        assert (vigente.iva, vigente.ganancia) == (10, 40)
        en_la_base = leido(bolsa)
        assert (en_la_base.baja, en_la_base.precio_venta, en_la_base.cant_stock) == (
            True,
            Decimal("11200.00"),
            10,
        )
        fraccionado = leido(bolsa.producto_fraccionado)
        assert (fraccionado.baja, fraccionado.precio_venta, fraccionado.cant_stock) == (
            True,
            Decimal("448.00"),
            50,
        )


# ############################################################################
# LOS NÚMEROS FUERA DE RANGO — D-700
# ############################################################################

PRECIO_FUERA = "El precio de compra no puede superar 99.999.999,99."
CONTENIDO_FUERA = "El contenido por paquete no puede superar 99.999.999,99."
STOCK_FUERA = "El stock no puede superar 99.999.999."
UMBRAL_FUERA = "El umbral mínimo no puede superar 2.147.483.647."
REPOSICION_FUERA = "La cantidad de reposición no puede superar 100.000."
GANANCIA_FUERA = "La ganancia no puede superar 2.147.483.647."
GIGANTE = Decimal("9" * 31)


def rechazo(operacion):
    """Los errores, por dato, de una operación que debe rechazarse."""
    with pytest.raises(ValidationError) as error:
        operacion()
    return error.value.message_dict


@pytest.mark.django_db
class TestNumerosFueraDeRangoModelo:
    def test_las_operaciones_con_numeros_fuera_de_rango(self, formula, paquete, datos_paquete):
        """[CP-1308]"""
        for valor in (Decimal("100000000.00"), GIGANTE):
            assert rechazo(
                lambda valor=valor: paquete.modificar(
                    **datos_modificacion(paquete, precio_compra=valor)
                )
            ) == {"precio_compra": [PRECIO_FUERA]}

        alta = dict(datos_paquete, cod_producto="NUE001")
        for cambios, esperado in (
            ({"precio_compra": GIGANTE}, {"precio_compra": [PRECIO_FUERA]}),
            ({"cant_paquete": Decimal("100000000")}, {"cant_paquete": [CONTENIDO_FUERA]}),
            ({"cant_stock": Decimal("100000000")}, {"cant_stock": [STOCK_FUERA]}),
            ({"umbral_minimo": 2147483648}, {"umbral_minimo": [UMBRAL_FUERA]}),
            ({"cant_reposicion": 100001}, {"cant_reposicion": [REPOSICION_FUERA]}),
        ):
            assert (
                rechazo(lambda cambios=cambios: ProductoEmpaquetado.crear(**dict(alta, **cambios)))
                == esperado
            ), cambios

        assert rechazo(lambda: paquete.modificar_umbral(2147483648)) == {
            "umbral_minimo": [UMBRAL_FUERA]
        }
        assert rechazo(lambda: formula.modificar(21, 2147483648)) == {"ganancia": [GANANCIA_FUERA]}

        paquete.refresh_from_db()
        formula.refresh_from_db()
        assert (paquete.precio_compra, paquete.umbral_minimo) == (Decimal("1000.00"), 10)
        assert (formula.iva, formula.ganancia) == (21, 103)
        assert ProductoEmpaquetado.objects.count() == 1


# ############################################################################
# APLICAR UN PRECIO DE COMPRA DESDE EL GRÁFICO DE PRECIOS — CU-40, CO-46, D-879
# ############################################################################


@pytest.mark.django_db
class TestAplicarPrecioDeCompra:
    def test_solo_el_precio(self, paquete):
        """[CP-1548]"""
        devuelto = paquete.aplicar_precio_compra(Decimal("705.31"))

        paquete.refresh_from_db()
        assert devuelto.pk == paquete.pk
        assert paquete.precio_compra == Decimal("705.31")
        assert paquete.precio_venta == Decimal("1579.89")  # 705,31 × 2,24
        assert paquete.nombre == "Caja de tornillos 6x40"

    def test_el_fraccionado_se_recalcula(self, paquete_fraccionable, fraccionado):
        """[CP-1549]"""
        paquete_fraccionable.aplicar_precio_compra(Decimal("900.00"))

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert paquete_fraccionable.precio_venta == Decimal("2016.00")  # 900 × 2,24
        assert fraccionado.precio_venta == Decimal("20.16")  # 2016 / 100
        assert fraccionado.nombre == "Caja de clavos 2 pulgadas - a granel"

    def test_con_el_nombre(self, paquete, paquete_fraccionable, fraccionado):
        """[CP-1550]"""
        paquete_fraccionable.aplicar_precio_compra(
            Decimal("900.00"), nombre="Caja de clavos punta paris 2 pulgadas"
        )
        paquete.aplicar_precio_compra(Decimal("705.31"), nombre="Tornillos 6x40 x100")

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        paquete.refresh_from_db()
        assert paquete_fraccionable.nombre == "Caja de clavos punta paris 2 pulgadas"
        assert fraccionado.nombre == "Caja de clavos punta paris 2 pulgadas - a granel"
        assert fraccionado.precio_venta == Decimal("20.16")
        assert (paquete.nombre, paquete.precio_compra) == ("Tornillos 6x40 x100", Decimal("705.31"))

    def test_un_producto_dado_de_baja(self, paquete):
        """[CP-1551]"""
        # Otro usuario lo da de baja después de que se leyó el producto.
        ProductoEmpaquetado.objects.get(pk=paquete.pk).dar_baja()

        with pytest.raises(ValidationError) as error:
            paquete.aplicar_precio_compra(Decimal("705.31"), nombre="Otro nombre")

        assert error.value.messages == ["No se puede modificar: el producto está dado de baja."]
        guardado = ProductoEmpaquetado.objects.get(pk=paquete.pk)
        assert (guardado.precio_compra, guardado.nombre) == (
            Decimal("1000.00"),
            "Caja de tornillos 6x40",
        )

    def test_si_algo_falla_no_cambia_nada(
        self, formula, paquete, paquete_fraccionable, fraccionado
    ):
        """[CP-1552]"""
        # Paso 1: con la fórmula vigente, el precio de venta superaría el máximo.
        FormulaCalculo.objects.filter(pk=formula.pk).update(ganancia=2147483647)
        with pytest.raises(ValidationError) as error:
            paquete.aplicar_precio_compra(Decimal("99999999.99"), nombre="Otro nombre")
        assert "precio_compra" in error.value.message_dict
        FormulaCalculo.objects.filter(pk=formula.pk).update(ganancia=103)

        # Paso 2: el nombre del fraccionado superaría los 100 caracteres.
        with pytest.raises(ValidationError):
            paquete_fraccionable.aplicar_precio_compra(Decimal("900.00"), nombre="n" * 95)

        paquete.refresh_from_db()
        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()
        assert (paquete.precio_compra, paquete.nombre) == (
            Decimal("1000.00"),
            "Caja de tornillos 6x40",
        )
        assert paquete_fraccionable.precio_compra == Decimal("1000.00")
        assert paquete_fraccionable.nombre == "Caja de clavos 2 pulgadas"
        assert fraccionado.nombre == "Caja de clavos 2 pulgadas - a granel"
        assert fraccionado.precio_venta == Decimal("22.40")


# ############################################################################
# 31. AUMENTAR EL STOCK DE UN EMPAQUETADO — D-1000
# ############################################################################


class TestAumentarElStock:
    def test_aumentar_el_stock_de_un_empaquetado(self, datos_paquete):
        """[CP-1853] pasos 1 y 2"""
        martillo = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Martillo carpintero",
                cod_producto="MAR001",
                cant_stock=Decimal("5"),
                umbral_minimo=10,
            )
        )
        pintura = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Pintura látex interior 4 L",
                cod_producto="PIN001",
                es_expirable=True,
                cant_paquete=Decimal("1"),
                cant_stock=Decimal("0"),
                umbral_minimo=5,
            )
        )
        assert martillo.estado_stock == "Stock bajo"

        devuelto = martillo.aumentar_stock(20)
        pintura.aumentar_stock(4)

        assert devuelto.pk == martillo.pk
        martillo.refresh_from_db()
        pintura.refresh_from_db()
        assert (martillo.cant_stock, martillo.estado_stock) == (Decimal("25"), "Stock ideal")
        assert (pintura.cant_stock, pintura.estado_stock) == (Decimal("4"), "Stock bajo")
        assert pintura.unidades_por_cargar() == 4
        assert not pintura.lotes.exists()

    def test_se_suma_sobre_el_stock_de_la_base(self, datos_paquete):
        """[CP-1853] paso 3"""
        martillo = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Martillo carpintero",
                cod_producto="MAR001",
                cant_stock=Decimal("5"),
                umbral_minimo=10,
            )
        )
        # Una venta hecha mientras tanto, directamente en la base.
        ProductoEmpaquetado.objects.filter(pk=martillo.pk).update(cant_stock=Decimal("3"))

        martillo.aumentar_stock(20)

        martillo.refresh_from_db()
        assert martillo.cant_stock == Decimal("23")

    @pytest.mark.parametrize("cantidad", [0, -3])
    def test_una_cantidad_que_no_es_mayor_a_cero(self, datos_paquete, cantidad):
        """[CP-1854]"""
        martillo = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Martillo carpintero",
                cod_producto="MAR001",
                cant_stock=Decimal("5"),
            )
        )

        with pytest.raises(ValidationError) as error:
            martillo.aumentar_stock(cantidad)

        assert "La cantidad a aumentar debe ser mayor a 0." in error.value.messages
        martillo.refresh_from_db()
        assert martillo.cant_stock == Decimal("5")
