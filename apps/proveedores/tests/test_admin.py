"""
Pruebas del panel de administración del módulo de Proveedores — Gestión Gama.

El admin es una herramienta de respaldo durante el desarrollo, como el de
clientes y el de descuentos (D-988, D-989): de un proveedor se modifican solo
el nombre, la dirección y el teléfono, con la operación del modelo; nada se
agrega ni se borra; la baja usa la operación del modelo; los catálogos, los
archivos, las consultas y las respuestas solo se consultan; nada se anuncia.
Las pruebas piden las páginas del admin con la sesión de un gerente con acceso
al admin y ejecutan la acción de la baja (D-991).

Fuentes: CU-29, CU-30 y las decisiones del autor D-772 a D-774 y D-988 a D-991.

Los nombres de las páginas del admin (admin:proveedores_<modelo>_changelist,
_change, _add y _delete) y de los campos del formulario son los que Django da
al admin; la acción se llama dar_de_baja, como en el admin de clientes.
"""

import re
import threading
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.contrib import admin, messages
from django.db import connection
from django.test import Client, RequestFactory
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.models import (
    ArchivoExcel,
    CatalogoPrecios,
    Consulta,
    ItemCatalogoPrecios,
    Proveedor,
    RespuestaProveedor,
)
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import datos_archivo, datos_item_catalogo
from .test_models import consulta_a, martillo_y_clavos  # noqa: F401 (fixture)


def pagina(modelo, vista, *argumentos):
    return reverse(f"admin:proveedores_{modelo._meta.model_name}_{vista}", args=argumentos)


def visible(respuesta):
    """El texto de la página, sin etiquetas y con los espacios unificados."""
    contenido = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", contenido)


@pytest.fixture
def gerente(db):
    """El gerente con acceso al admin."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        correo_usuario="admin@gama.com",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def navegador_admin(gerente):
    navegador = Client()
    navegador.force_login(gerente)
    return navegador


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def proveedores(gerente, perez, lopez, gomez, martillo_y_clavos):
    """
    Pérez, con el catálogo de lista_perez.xlsx (LT-01 MAR001 y LT-02 CLV001);
    López, con la consulta pendiente CON-00000001 (20 MAR001 y 5 CLV001);
    Gómez, dado de baja.
    """
    martillo, clavos = martillo_y_clavos
    catalogo = CatalogoPrecios.objects.create(proveedor=perez)
    ItemCatalogoPrecios.objects.create(
        **datos_item_catalogo(
            catalogo,
            cod_prod_prov="LT-01",
            cod_producto="MAR001",
            nombre_producto="Martillo carpintero",
            precio_compra=Decimal("9500.00"),
        )
    )
    ItemCatalogoPrecios.objects.create(
        **datos_item_catalogo(
            catalogo,
            cod_prod_prov="LT-02",
            cod_producto="CLV001",
            nombre_producto="Caja de clavos 2 pulgadas",
            precio_compra=Decimal("1200.00"),
        )
    )
    ArchivoExcel.objects.create(**datos_archivo(perez))
    consulta_a(gerente, [lopez], [(martillo, 20), (clavos, 5)])
    return perez, lopez, gomez


def datos_del_formulario(proveedor, **cambios):
    datos = {
        "nombre_proveedor": proveedor.nombre_proveedor,
        "direccion_proveedor": proveedor.direccion_proveedor,
        "telefono_proveedor": proveedor.telefono_proveedor,
    }
    datos.update(cambios)
    return datos


def pedido_del_gerente(gerente):
    pedido = RequestFactory().get("/admin/")
    pedido.user = gerente
    return pedido


# ############################################################################
# 22. EL ADMIN — D-988, D-989, D-991
# ############################################################################


@pytest.mark.django_db
class TestAdminProveedores:
    def test_lo_que_no_se_hace_desde_el_admin_de_proveedores(self, navegador_admin, proveedores):
        """[CP-1825]"""
        _, lopez, _ = proveedores
        lista = navegador_admin.get(pagina(Proveedor, "changelist")).content.decode()
        assert pagina(Proveedor, "add") not in lista
        assert 'value="delete_selected"' not in lista
        assert navegador_admin.get(pagina(Proveedor, "add")).status_code == 403
        respuesta = navegador_admin.post(pagina(Proveedor, "delete", lopez.pk), {"post": "yes"})
        assert respuesta.status_code == 403
        assert Proveedor.objects.count() == 3

        # Los catálogos, los archivos, las consultas y las respuestas solo se consultan.
        for modelo in (CatalogoPrecios, ArchivoExcel, Consulta, RespuestaProveedor):
            registro = modelo.objects.first()
            lista = navegador_admin.get(pagina(modelo, "changelist"))
            assert lista.status_code == 200, modelo
            assert pagina(modelo, "add") not in lista.content.decode(), modelo
            assert navegador_admin.get(pagina(modelo, "change", registro.pk)).status_code == 200
            assert navegador_admin.get(pagina(modelo, "add")).status_code == 403, modelo
            assert (
                navegador_admin.post(pagina(modelo, "change", registro.pk), {}).status_code == 403
            ), modelo
            respuesta = navegador_admin.post(pagina(modelo, "delete", registro.pk), {"post": "yes"})
            assert respuesta.status_code == 403, modelo
        assert (
            CatalogoPrecios.objects.count(),
            ItemCatalogoPrecios.objects.count(),
            ArchivoExcel.objects.count(),
            Consulta.objects.count(),
            RespuestaProveedor.objects.count(),
        ) == (1, 2, 1, 1, 1)

    def test_modificar_un_proveedor_desde_el_admin(
        self, navegador_admin, gerente, proveedores, anuncios
    ):
        """[CP-1826]"""
        perez, _, gomez = proveedores
        proveedor_admin = admin.site._registry[Proveedor]
        pedido = pedido_del_gerente(gerente)
        editables = set(proveedor_admin.get_form(pedido, perez, change=True).base_fields)
        assert editables == {"nombre_proveedor", "direccion_proveedor", "telefono_proveedor"}

        respuesta = navegador_admin.post(
            pagina(Proveedor, "change", perez.pk),
            datos_del_formulario(
                perez,
                nombre_proveedor=" Distribuidora Pérez Hnos. ",
                telefono_proveedor="3874999999",
                correo_proveedor="otro@perez.com.ar",
            ),
        )
        assert respuesta.status_code == 302
        perez.refresh_from_db()
        assert (perez.nombre_proveedor, perez.telefono_proveedor, perez.correo_proveedor) == (
            "Distribuidora Pérez Hnos.",
            "3874999999",
            "ventas@perez.com.ar",
        )

        respuesta = navegador_admin.post(
            pagina(Proveedor, "change", perez.pk),
            datos_del_formulario(perez, nombre_proveedor="   "),
        )
        assert respuesta.status_code == 200
        assert "El nombre es obligatorio." in respuesta.content.decode()
        perez.refresh_from_db()
        assert perez.nombre_proveedor == "Distribuidora Pérez Hnos."

        # Un proveedor dado de baja solo se consulta.
        assert proveedor_admin.get_form(pedido, gomez, change=True).base_fields == {}
        navegador_admin.post(
            pagina(Proveedor, "change", gomez.pk),
            datos_del_formulario(gomez, nombre_proveedor="Ferretera Gómez Hnos."),
        )
        gomez.refresh_from_db()
        assert gomez.nombre_proveedor == "Ferretera Gómez"
        assert anuncios == []

    def test_dar_de_baja_desde_el_admin(self, navegador_admin, proveedores, anuncios):
        """[CP-1827]"""
        perez, lopez, gomez = proveedores
        respuesta = navegador_admin.post(
            pagina(Proveedor, "changelist"),
            {"action": "dar_de_baja", "_selected_action": [perez.pk, lopez.pk, gomez.pk]},
            follow=True,
        )

        avisos = {str(aviso): aviso.level for aviso in respuesta.context["messages"]}
        assert avisos == {
            "Distribuidora Pérez S.R.L.: dado de baja.": messages.INFO,
            "López Herramientas: El proveedor tiene pedidos o consultas de disponibilidad "
            "pendientes: CON-00000001.": messages.ERROR,
            "Ferretera Gómez: El proveedor ya está dado de baja.": messages.ERROR,
        }
        estados = dict(Proveedor.objects.values_list("correo_proveedor", "baja"))
        assert estados == {
            "ventas@perez.com.ar": True,
            "contacto@lopez.com": False,
            "pedidos@gomez.com": True,
        }
        assert anuncios == []

    def test_busqueda_y_filtro_en_el_admin_de_proveedores(self, navegador_admin, proveedores):
        """[CP-1828]"""
        lista = pagina(Proveedor, "changelist")
        for buscado, esperado in (
            ("lópez", ["López Herramientas"]),
            ("pedidos@gomez", ["Ferretera Gómez"]),
        ):
            respuesta = navegador_admin.get(lista, {"q": buscado})
            assert [str(p) for p in respuesta.context["cl"].result_list] == esperado, buscado

        respuesta = navegador_admin.get(lista, {"baja__exact": "1"})
        assert [str(p) for p in respuesta.context["cl"].result_list] == ["Ferretera Gómez"]
        respuesta = navegador_admin.get(lista, {"baja__exact": "0"})
        assert [str(p) for p in respuesta.context["cl"].result_list] == [
            "Distribuidora Pérez S.R.L.",
            "López Herramientas",
        ]

        respuesta = navegador_admin.get(lista)
        cl = respuesta.context["cl"]
        assert [str(p) for p in cl.result_list] == [
            "Distribuidora Pérez S.R.L.",
            "Ferretera Gómez",
            "López Herramientas",
        ]
        assert list(cl.list_display)[1:] == [
            "nombre_proveedor",
            "correo_proveedor",
            "telefono_proveedor",
            "direccion_proveedor",
            "baja",
        ]
        assert [filtro.field_path for filtro in cl.filter_specs] == ["baja"]

    def test_el_catalogo_y_los_archivos_en_el_admin(self, navegador_admin, proveedores):
        """[CP-1830]"""
        perez = proveedores[0]
        catalogo = CatalogoPrecios.objects.get(proveedor=perez)

        detalle = visible(navegador_admin.get(pagina(CatalogoPrecios, "change", catalogo.pk)))
        assert "Catálogo de Distribuidora Pérez S.R.L." in detalle
        assert re.search(r"LT-01 MAR001 Martillo carpintero 9\.?500,00", detalle)
        assert re.search(r"LT-02 CLV001 Caja de clavos 2 pulgadas 1\.?200,00", detalle)
        # Las filas se muestran, pero no se pueden cambiar.
        formulario = navegador_admin.get(pagina(CatalogoPrecios, "change", catalogo.pk))
        assert 'name="items-0-precio_compra"' not in formulario.content.decode()

        archivos = navegador_admin.get(pagina(ArchivoExcel, "changelist"))
        assert [str(a) for a in archivos.context["cl"].result_list] == ["lista_perez.xlsx"]
        fila = visible(archivos)
        assert "lista_perez.xlsx" in fila and "Distribuidora Pérez S.R.L." in fila

    def test_las_consultas_y_las_respuestas_en_el_admin(
        self, navegador_admin, gerente, proveedores, martillo_y_clavos
    ):
        """[CP-1831]"""
        perez, lopez, _ = proveedores
        # Otra consulta, para que la búsqueda y el filtro tengan algo que dejar afuera.
        otra = consulta_a(gerente, [perez], [(martillo_y_clavos[0], 20)], numero=2)
        un_dia = timedelta(days=1)
        Consulta.objects.filter(pk=otra.pk).update(
            estado="Finalizada",
            fecha_hora_creacion=otra.fecha_hora_creacion + un_dia,
            fecha_hora_expiracion=otra.fecha_hora_expiracion + un_dia,
        )
        consulta = Consulta.objects.get(cod_consulta="CON-00000001")
        respuesta_lopez = RespuestaProveedor.objects.get(proveedor=lopez)
        lista = pagina(Consulta, "changelist")
        pedido = navegador_admin.get(lista)
        assert [str(c) for c in pedido.context["cl"].result_list] == [
            "CON-00000002",
            "CON-00000001",
        ]
        assert [filtro.field_path for filtro in pedido.context["cl"].filter_specs] == ["estado"]
        for parametros in ({"q": "00000001"}, {"estado__exact": "Pendiente"}):
            pedido = navegador_admin.get(lista, parametros)
            assert [str(c) for c in pedido.context["cl"].result_list] == ["CON-00000001"]

        paginas = [
            navegador_admin.get(lista),
            navegador_admin.get(pagina(Consulta, "change", consulta.pk)),
            navegador_admin.get(pagina(RespuestaProveedor, "changelist")),
            navegador_admin.get(pagina(RespuestaProveedor, "change", respuesta_lopez.pk)),
        ]
        assert "López Herramientas" in visible(paginas[1])
        detalle = visible(paginas[3])
        assert re.search(r"Martillo carpintero.*?\b20\b", detalle)
        assert re.search(r"Caja de clavos 2 pulgadas.*?\b5\b", detalle)
        for respuesta in paginas:
            assert respuesta_lopez.codigo_enlace not in respuesta.content.decode()


@pytest.mark.django_db(transaction=True)
class TestAdminProveedoresSimultaneo:
    def test_la_modificacion_no_reactiva_a_un_proveedor_dado_de_baja(self, gerente, proveedores):
        """[CP-1829]"""
        perez = proveedores[0]
        proveedor_admin = admin.site._registry[Proveedor]
        guardar_formulario = proveedor_admin.save_form

        def otro_usuario_lo_da_de_baja(pedido, formulario, change):
            # Justo antes de guardar, otro usuario, con su propia conexión, lo da de baja.
            hilo = threading.Thread(target=dar_de_baja_en_otra_conexion, args=(perez.pk,))
            hilo.start()
            hilo.join(timeout=30)
            return guardar_formulario(pedido, formulario, change)

        navegador = Client(raise_request_exception=False)
        navegador.force_login(gerente)
        with patch.object(proveedor_admin, "save_form", otro_usuario_lo_da_de_baja):
            navegador.post(
                pagina(Proveedor, "change", perez.pk),
                datos_del_formulario(perez, telefono_proveedor="3874999999"),
            )

        perez.refresh_from_db()
        assert (perez.baja, perez.telefono_proveedor) == (True, "3874123456")


def dar_de_baja_en_otra_conexion(pk):
    try:
        Proveedor.objects.get(pk=pk).dar_baja()
    finally:
        connection.close()
