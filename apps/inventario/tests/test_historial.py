"""
Pruebas del historial de cambios de los productos (CU-121) — Gestión Gama.

Pruebas unitarias e integración del modelo: cada una ejecuta una operación del
inventario sobre la base de prueba y verifica las entradas que quedan en el
historial del producto.

Fuentes: CU-01, CU-02, CU-04, CU-05, CU-23, CU-25, CU-26, CU-121, el modelo
relacional (HistorialProducto) y las decisiones del autor D-282 a D-287.

El historial guarda el estado del producto después de cada alta o cambio de sus
datos (D-282): en un empaquetado, el nombre, el código, el tipo, las
clasificaciones (por su nombre), los precios, el umbral mínimo y la cantidad de
reposición; en un fraccionado, lo mismo salvo el precio de compra, el umbral y la
reposición, que no tiene. El stock y la baja no generan entradas (D-283).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - pedidos, proveedores, reservas y descuentos (DEP-01 a DEP-04), al dar de baja;
  - base de datos: para simular una falla, el guardado de la entrada lanza
    DatabaseError.
"""

from decimal import Decimal
from io import StringIO
from unittest.mock import patch

import pytest
from django.contrib import admin
from django.core.management import call_command
from django.db import DatabaseError
from django.test import RequestFactory
from django.utils import timezone

from apps.inventario.models import (
    FormulaCalculo,
    HistorialProducto,
    Marca,
    Producto,
    ProductoEmpaquetado,
)
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

from .test_models import cambiar_stock, datos_modificacion, sin_pendientes


def entradas(producto):
    """Las entradas del historial del producto, de la más vieja a la más nueva."""
    return list(HistorialProducto.objects.filter(producto=producto).order_by("fecha_hora", "pk"))


def estado(entrada):
    """Los datos que guarda una entrada, sin la fecha y hora."""
    return {
        "tipo_producto": entrada.tipo_producto,
        "cod_producto": entrada.cod_producto,
        "nombre": entrada.nombre,
        "precio_venta": entrada.precio_venta,
        "precio_compra": entrada.precio_compra,
        "categoria": entrada.categoria,
        "marca": entrada.marca,
        "tamano": entrada.tamano,
        "modelo": entrada.modelo,
        "umbral_minimo": entrada.umbral_minimo,
        "cant_reposicion": entrada.cant_reposicion,
    }


# Lo que guarda el alta de TOR001 (conftest): precio de compra 1000 → venta 2240,00.
TOR001 = {
    "tipo_producto": "Empaquetado",
    "cod_producto": "TOR001",
    "nombre": "Caja de tornillos 6x40",
    "precio_venta": Decimal("2240.00"),
    "precio_compra": Decimal("1000.00"),
    "categoria": "Fijaciones",
    "marca": "Bahco",
    "tamano": "6x40 mm",
    "modelo": "B640",
    "umbral_minimo": 10,
    "cant_reposicion": 20,
}


# ############################################################################
# 20. HISTORIAL DE CAMBIOS DEL PRODUCTO — CU-121, D-282 a D-287
# ############################################################################


class TestHistorialProducto:
    def test_el_alta_registra_el_estado_inicial(self, datos_paquete):
        """[CP-537]"""
        antes = timezone.now()
        paquete = ProductoEmpaquetado.crear(**datos_paquete)

        (entrada,) = entradas(paquete)
        assert estado(entrada) == TOR001
        assert antes <= entrada.fecha_hora <= timezone.now()

    def test_el_alta_de_un_fraccionable_registra_los_dos(self, paquete_fraccionable, fraccionado):
        """[CP-538]"""
        assert len(entradas(paquete_fraccionable)) == 1
        (entrada,) = entradas(fraccionado)
        # El fraccionado no tiene precio de compra, umbral ni reposición (D-282).
        assert estado(entrada) == {
            "tipo_producto": "Fraccionado",
            "cod_producto": "CLV001F",
            "nombre": "Caja de clavos 2 pulgadas - a granel",
            "precio_venta": Decimal("22.40"),
            "precio_compra": None,
            "categoria": "Fijaciones",
            "marca": "Bahco",
            "tamano": "6x40 mm",
            "modelo": "B640",
            "umbral_minimo": None,
            "cant_reposicion": None,
        }

    @pytest.mark.parametrize(
        "cambios, esperado",
        [
            ({"nombre": "Tornillos 6x40"}, {"nombre": "Tornillos 6x40"}),
            (
                {"precio_compra": Decimal("2000")},
                {"precio_compra": Decimal("2000.00"), "precio_venta": Decimal("4480.00")},
            ),
            ({"cant_reposicion": 50}, {"cant_reposicion": 50}),
        ],
        ids=["nombre", "precio", "reposicion"],
    )
    def test_modificar_registra_el_estado_nuevo(self, paquete, cambios, esperado):
        """[CP-539]"""
        paquete.modificar(**datos_modificacion(paquete, **cambios))

        inicial, nueva = entradas(paquete)
        assert estado(inicial) == TOR001
        assert estado(nueva) == {**TOR001, **esperado}

    def test_modificar_una_clasificacion_registra_el_nombre(self, paquete):
        """[CP-540]"""
        otra = Marca.objects.create(nombre="Tramontina")

        paquete.modificar(**datos_modificacion(paquete, marca=otra))

        assert estado(entradas(paquete)[-1]) == {**TOR001, "marca": "Tramontina"}

    @pytest.mark.parametrize(
        "cambios, registra_el_fraccionado",
        [
            ({"nombre": "Clavos 2 pulgadas"}, False),  # el fraccionado no hereda el nombre
            ({"cant_reposicion": 50}, False),
            ({"precio_compra": Decimal("2000")}, True),  # hereda el precio de venta
            ({"marca": "otra"}, True),  # hereda las clasificaciones
        ],
        ids=["nombre", "reposicion", "precio", "marca"],
    )
    def test_lo_que_hereda_el_fraccionado_tambien_se_registra(
        self, paquete_fraccionable, fraccionado, cambios, registra_el_fraccionado
    ):
        """[CP-541]"""
        if cambios.get("marca") == "otra":
            cambios = {"marca": Marca.objects.create(nombre="Tramontina")}

        paquete_fraccionable.modificar(**datos_modificacion(paquete_fraccionable, **cambios))

        assert len(entradas(paquete_fraccionable)) == 2
        assert len(entradas(fraccionado)) == (2 if registra_el_fraccionado else 1)
        if registra_el_fraccionado:
            fraccionado.refresh_from_db()
            ultima = entradas(fraccionado)[-1]
            assert ultima.precio_venta == fraccionado.precio_venta
            assert ultima.marca == fraccionado.marca.nombre

    def test_modificar_sin_cambios_no_registra(self, paquete_fraccionable, fraccionado):
        """[CP-542]"""
        paquete_fraccionable.modificar(**datos_modificacion(paquete_fraccionable))
        paquete_fraccionable.modificar_umbral(paquete_fraccionable.umbral_minimo)
        fraccionado.modificar(fraccionado.nombre)

        assert len(entradas(paquete_fraccionable)) == 1
        assert len(entradas(fraccionado)) == 1

    def test_modificar_el_umbral_registra(self, paquete):
        """[CP-543]"""
        paquete.modificar_umbral(25)

        assert estado(entradas(paquete)[-1]) == {**TOR001, "umbral_minimo": 25}

    def test_modificar_el_fraccionado_registra_solo_el_fraccionado(
        self, paquete_fraccionable, fraccionado
    ):
        """[CP-544]"""
        fraccionado.modificar("Clavos sueltos")

        assert len(entradas(paquete_fraccionable)) == 1
        assert entradas(fraccionado)[-1].nombre == "Clavos sueltos"

    def test_modificar_la_formula_registra_los_precios_que_cambian(
        self, paquete, paquete_fraccionable, fraccionado, datos_paquete
    ):
        """[CP-545]"""
        sin_precio = ProductoEmpaquetado.crear(
            **dict(datos_paquete, cod_producto="TOR009", nombre="Sin precio", precio_compra=None)
        )

        FormulaCalculo.obtener_formula().modificar(21, 50)  # factor 1,71

        for producto in (paquete, paquete_fraccionable, fraccionado):
            producto.refresh_from_db()
            inicial, nueva = entradas(producto)
            assert nueva.precio_venta == producto.precio_venta != inicial.precio_venta
        # Con precio de compra 0, su precio de venta no cambia: no se registra.
        assert len(entradas(sin_precio)) == 1

    def test_el_stock_y_la_baja_no_se_registran(self, paquete, paquete_fraccionable, fraccionado):
        """[CP-546]"""
        cambiar_stock(paquete, Decimal("35"))
        paquete_fraccionable.fraccionar(2)  # cambia el stock de los dos
        with sin_pendientes():
            paquete.dar_baja()

        assert len(entradas(paquete)) == 1
        assert len(entradas(paquete_fraccionable)) == 1
        assert len(entradas(fraccionado)) == 1

    def test_si_falla_el_registro_no_se_guarda_nada(self, paquete, datos_paquete):
        """[CP-547]"""
        with patch.object(HistorialProducto, "save", side_effect=DatabaseError("conexión perdida")):
            with pytest.raises(DatabaseError):
                ProductoEmpaquetado.crear(
                    **dict(
                        datos_paquete,
                        cod_producto="TOR002",
                        es_fraccionable=True,
                        cod_fraccionable="TOR002F",
                    )
                )
            with pytest.raises(DatabaseError):
                paquete.modificar(**datos_modificacion(paquete, nombre="Tornillos 6x40"))

        assert not Producto.objects.filter(cod_producto__in=["TOR002", "TOR002F"]).exists()
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert len(entradas(paquete)) == 1

    def test_la_baja_conserva_el_historial(self, paquete):
        """[CP-548]"""
        paquete.modificar(**datos_modificacion(paquete, nombre="Tornillos 6x40"))
        with sin_pendientes():
            paquete.dar_baja()

        assert len(entradas(paquete)) == 2

    def test_poblar_inventario_registra_el_alta_de_cada_producto(self, db):
        """[CP-549]"""
        # Una parte del catálogo, para no cargar los 1000 artículos (D-757).
        call_command("poblar_inventario", "--cantidad", "150", stdout=StringIO())

        for producto in Producto.objects.all():
            assert len(entradas(producto)) == 1, producto.cod_producto
        # Limpiar borra los productos con su historial (D-286).
        call_command("poblar_inventario", "--limpiar", "--cantidad", "150", stdout=StringIO())
        assert HistorialProducto.objects.count() == Producto.objects.count()

    def test_el_historial_se_consulta_en_el_admin(self, paquete):
        """[CP-550]"""
        pedido = RequestFactory().get("/admin/")
        pedido.user = crear_usuario(
            roles=Rol.objects.filter(pk=1),
            correo_usuario="gerente@gama.com",
            is_staff=True,
            is_superuser=True,
        )
        historial_admin = admin.site._registry[HistorialProducto]
        entrada = entradas(paquete)[0]

        assert historial_admin.has_view_permission(pedido, entrada)
        assert not historial_admin.has_add_permission(pedido)
        assert not historial_admin.has_change_permission(pedido, entrada)
        assert not historial_admin.has_delete_permission(pedido, entrada)
