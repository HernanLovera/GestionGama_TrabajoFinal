"""
Pruebas del panel de administración de los productos — Gestión Gama.

El admin es una herramienta de respaldo durante el desarrollo. Al modificar un
producto existente guarda con las operaciones del modelo (D-533): así usa el
stock de la base y no reactiva un producto dado de baja (D-530, D-531). Un
producto dado de baja solo se consulta. Las pruebas piden las páginas del
admin con la sesión de un gerente con acceso al admin; la otra operación se
hace desde otra conexión justo antes de guardar (técnica de D-514, D-534).

Fuentes: CU-02, CU-03, CU-05, CU-26 y las decisiones del autor D-530, D-531,
D-533 y D-534.

Los nombres de las páginas del admin (admin:inventario_<modelo>_change) y de
los campos del formulario son los que Django da al admin.
"""

from decimal import Decimal
from unittest.mock import patch

import pytest
from django.contrib import admin
from django.test import Client, RequestFactory
from django.urls import reverse

from apps.inventario.models import ProductoEmpaquetado, ProductoFraccionado
from apps.ventas.tests.test_registro import en_otra_conexion
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

from .test_models import ModificacionesSimultaneas, leido, lotes_de, vender

NUEVO_NOMBRE = "Bolsa de cemento portland 25 kg"


def pagina(producto):
    return reverse(f"admin:inventario_{producto._meta.model_name}_change", args=[producto.pk])


def datos_del_paquete(paquete, **cambios):
    """Los datos que el admin deja modificar de un empaquetado existente."""
    datos = {
        "nombre": paquete.nombre,
        "marca": paquete.marca.pk,
        "modelo": paquete.modelo.pk,
        "categoria": paquete.categoria.pk,
        "tamano": paquete.tamano.pk,
        "precio_compra": str(paquete.precio_compra),
        "umbral_minimo": str(paquete.umbral_minimo),
        "cant_reposicion": str(paquete.cant_reposicion),
    }
    datos.update(cambios)
    return datos


def antes_de_guardar(modelo, operacion):
    """
    Reemplaza el paso del admin previo al guardado: primero otro usuario, con
    su propia conexión, hace la operación; después sigue el admin.
    """
    modelo_admin = admin.site._registry[modelo]
    guardar_formulario = modelo_admin.save_form

    def otro_usuario_primero(pedido, formulario, change):
        hilo, salida = en_otra_conexion(operacion)
        hilo.join(timeout=30)
        assert "error" not in salida
        return guardar_formulario(pedido, formulario, change)

    return patch.object(modelo_admin, "save_form", otro_usuario_primero)


class AdminDeProductos(ModificacionesSimultaneas):
    @pytest.fixture
    def gerente(self, db):
        """El gerente con acceso al admin."""
        return crear_usuario(
            roles=Rol.objects.filter(pk=1),
            correo_usuario="admin@gama.com",
            is_staff=True,
            is_superuser=True,
        )

    @pytest.fixture
    def navegador(self, gerente):
        navegador = Client(raise_request_exception=False)
        navegador.force_login(gerente)
        return navegador


@pytest.mark.django_db(transaction=True)
class TestModificarDesdeElAdmin(AdminDeProductos):
    def test_el_empaquetado_usa_el_stock_de_la_base(self, navegador, cajero, bolsa, descuento):
        """[CP-1027]"""
        registrar = vender(cajero, [("CEM001", Decimal("1"))])

        with antes_de_guardar(ProductoEmpaquetado, registrar):
            respuesta = navegador.post(
                pagina(bolsa), datos_del_paquete(bolsa, nombre=NUEVO_NOMBRE, umbral_minimo="12")
            )

        assert respuesta.status_code == 302
        en_la_base = leido(bolsa)
        assert (
            en_la_base.nombre,
            en_la_base.umbral_minimo,
            en_la_base.cant_stock,
            en_la_base.estado_stock,
        ) == (NUEVO_NOMBRE, 12, 9, "Stock bajo")
        assert sum(cantidad for cantidad, _ in lotes_de(descuento)) == 9

    def test_el_fraccionado_usa_el_stock_de_la_base(self, navegador, cajero, bolsa):
        """[CP-1027]"""
        fraccionado = leido(bolsa.producto_fraccionado)
        registrar = vender(cajero, [("CEM001F", Decimal("5"))])

        with antes_de_guardar(ProductoFraccionado, registrar):
            respuesta = navegador.post(pagina(fraccionado), {"nombre": "Cemento suelto"})

        assert respuesta.status_code == 302
        en_la_base = leido(fraccionado)
        assert (en_la_base.nombre, en_la_base.cant_stock) == ("Cemento suelto", 45)

    def test_la_modificacion_no_reactiva_un_producto_dado_de_baja(self, navegador, bolsa):
        """[CP-1028]"""
        with antes_de_guardar(ProductoEmpaquetado, lambda: leido(bolsa).dar_baja()):
            respuesta = navegador.post(pagina(bolsa), datos_del_paquete(bolsa, nombre=NUEVO_NOMBRE))

        assert respuesta.status_code == 500
        en_la_base = leido(bolsa)
        assert (en_la_base.baja, en_la_base.nombre) == (True, "Bolsa de cemento 25 kg")


class TestProductoDadoDeBajaEnElAdmin(AdminDeProductos):
    def test_un_producto_dado_de_baja_solo_se_consulta(self, navegador, gerente, bolsa):
        """[CP-1028]"""
        leido(bolsa).dar_baja()
        paquete = leido(bolsa)
        fraccionado = leido(bolsa.producto_fraccionado)
        pedido = RequestFactory().get("/admin/")
        pedido.user = gerente

        for producto in (paquete, fraccionado):
            modelo_admin = admin.site._registry[type(producto)]
            assert modelo_admin.get_form(pedido, producto, change=True).base_fields == {}
            navegador.post(pagina(producto), {"nombre": "Otro nombre"})

        assert leido(paquete).nombre == "Bolsa de cemento 25 kg"
        assert leido(fraccionado).nombre == "Bolsa de cemento 25 kg - a granel"


class TestAltaDesdeElAdmin(AdminDeProductos):
    def test_el_alta_desde_el_admin(self, navegador, formula, categoria, marca, modelo, tamano):
        """[CP-1031]"""
        respuesta = navegador.post(
            reverse("admin:inventario_productoempaquetado_add"),
            {
                "cod_producto": "CLV001",
                "nombre": "Caja de clavos 2 pulgadas",
                "marca": marca.pk,
                "modelo": modelo.pk,
                "categoria": categoria.pk,
                "tamano": tamano.pk,
                "tipo_medicion": "Unidades",
                "es_fraccionable": "on",
                "cant_paquete": "100",
                "precio_compra": "1000.00",
                "cant_stock": "40",
                "umbral_minimo": "10",
                "cant_reposicion": "20",
            },
        )

        assert respuesta.status_code == 302
        paquete = ProductoEmpaquetado.objects.get(cod_producto="CLV001")
        assert (
            paquete.nombre,
            paquete.es_fraccionable,
            paquete.es_expirable,
            paquete.cant_paquete,
            paquete.precio_compra,
            paquete.precio_venta,
            paquete.cant_stock,
            paquete.umbral_minimo,
            paquete.cant_reposicion,
            paquete.estado_stock,
        ) == (
            "Caja de clavos 2 pulgadas",
            True,
            False,
            100,
            Decimal("1000.00"),
            Decimal("2240.00"),
            40,
            10,
            20,
            "Stock ideal",
        )

        respuesta = navegador.post(
            reverse("admin:inventario_productofraccionado_add"),
            {"cod_producto": "CLV001F", "nombre": "Clavos sueltos", "producto_origen": paquete.pk},
        )

        assert respuesta.status_code == 302
        fraccionado = ProductoFraccionado.objects.get(cod_producto="CLV001F")
        assert (
            fraccionado.nombre,
            fraccionado.producto_origen_id,
            fraccionado.precio_venta,
            fraccionado.cant_stock,
        ) == ("Clavos sueltos", paquete.pk, Decimal("22.40"), 0)
