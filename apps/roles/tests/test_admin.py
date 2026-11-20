"""
Pruebas del panel de administración del módulo de Roles — Gestión Gama.

El admin es una herramienta de respaldo durante el desarrollo, como el de
clientes (D-548): de un rol se modifican solo el nombre y la descripción, con la
operación del modelo; el rol de gerente y los dados de baja solo se consultan;
no se agregan roles ni se borra ninguno; la baja usa la operación del modelo; los
permisos solo se consultan. Las pruebas piden las páginas del admin con la
sesión de un superusuario (D-549).

Fuentes: CU-71, CU-72, RF-21 y las decisiones del autor D-543, D-545, D-546 y
D-548.

Los nombres de las páginas del admin (admin:roles_<modelo>_changelist, _change,
_add y _delete) y de los campos del formulario son los que Django da al admin;
la acción se llama dar_de_baja, como en el admin de clientes.
"""

import threading
from unittest.mock import patch

import pytest
from django.contrib import admin, messages
from django.db import connection
from django.test import Client, RequestFactory
from django.urls import reverse

from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import nombres_de


def pagina(modelo, vista, *argumentos):
    return reverse(f"admin:roles_{modelo._meta.model_name}_{vista}", args=argumentos)


@pytest.fixture
def superusuario(db):
    """
    El usuario gerente, con acceso al admin. En las pruebas con dos conexiones
    la base puede estar vaciada (D-549): entonces queda sin roles, porque el
    admin solo pide el superusuario.
    """
    return crear_usuario(roles=Rol.objects.filter(pk=1), is_staff=True, is_superuser=True)


@pytest.fixture
def navegador_admin(superusuario):
    navegador = Client()
    navegador.force_login(superusuario)
    return navegador


@pytest.fixture
def pedido(superusuario):
    """Un pedido del superusuario, para consultar el formulario del admin."""
    pedido = RequestFactory().get("/admin/")
    pedido.user = superusuario
    return pedido


def datos_de(rol):
    rol.refresh_from_db()
    return (rol.nombre_rol, rol.descripcion, rol.baja, nombres_de(rol))


# ############################################################################
# 6. EL ADMIN — D-548
# ############################################################################


@pytest.mark.django_db
class TestAdminRoles:
    def test_lo_que_no_se_hace_desde_el_admin_de_roles(self, navegador_admin, cajero, gerente_rol):
        """[CP-1061]"""
        lista = navegador_admin.get(pagina(Rol, "changelist"))
        assert lista.status_code == 200
        contenido = lista.content.decode()
        assert pagina(Rol, "add") not in contenido
        assert 'value="delete_selected"' not in contenido
        assert navegador_admin.get(pagina(Rol, "add")).status_code == 403
        for rol in (cajero, gerente_rol):
            respuesta = navegador_admin.post(pagina(Rol, "delete", rol.pk), {"post": "yes"})
            assert respuesta.status_code == 403
        assert Rol.objects.count() == 3

        ver_ventas = Permiso.objects.get(nombre="ventas.ver_ventas")
        antes = (ver_ventas.nombre, ver_ventas.descripcion)
        lista = navegador_admin.get(pagina(Permiso, "changelist"))
        assert lista.status_code == 200
        assert pagina(Permiso, "add") not in lista.content.decode()
        assert navegador_admin.get(pagina(Permiso, "change", ver_ventas.pk)).status_code == 200
        assert navegador_admin.get(pagina(Permiso, "add")).status_code == 403
        respuesta = navegador_admin.post(
            pagina(Permiso, "change", ver_ventas.pk),
            {"nombre": "ventas.ver", "descripcion": "Otra."},
        )
        assert respuesta.status_code == 403
        respuesta = navegador_admin.post(pagina(Permiso, "delete", ver_ventas.pk), {"post": "yes"})
        assert respuesta.status_code == 403
        ver_ventas.refresh_from_db()
        assert (ver_ventas.nombre, ver_ventas.descripcion) == antes
        assert Permiso.objects.count() == 40

    def test_modificar_un_rol_desde_el_admin(self, navegador_admin, pedido, cajero):
        """[CP-1062]"""
        rol_admin = admin.site._registry[Rol]
        editables = set(rol_admin.get_form(pedido, cajero, change=True).base_fields)
        assert editables == {"nombre_rol", "descripcion"}

        anular = Permiso.objects.get(nombre="ventas.anular_venta")
        respuesta = navegador_admin.post(
            pagina(Rol, "change", cajero.pk),
            {
                "nombre_rol": "Cajero principal",
                "descripcion": "Registra, cobra y anula ventas.",
                "permisos": [anular.pk],
            },
        )
        assert respuesta.status_code == 302
        assert datos_de(cajero) == (
            "Cajero principal",
            "Registra, cobra y anula ventas.",
            False,
            {"ventas.ver_ventas", "ventas.registrar_venta"},
        )

        respuesta = navegador_admin.post(
            pagina(Rol, "change", cajero.pk),
            {"nombre_rol": "Empleado", "descripcion": "Registra, cobra y anula ventas."},
        )
        assert respuesta.status_code == 200
        assert "Ya existe un rol con ese nombre." in respuesta.content.decode()
        assert datos_de(cajero)[0] == "Cajero principal"

    def test_el_rol_de_gerente_y_los_dados_de_baja_solo_se_consultan(
        self, navegador_admin, pedido, gerente_rol, repositor
    ):
        """[CP-1063]"""
        rol_admin = admin.site._registry[Rol]
        for rol in (gerente_rol, repositor):
            antes = datos_de(rol)
            assert navegador_admin.get(pagina(Rol, "change", rol.pk)).status_code == 200
            assert rol_admin.get_form(pedido, rol, change=True).base_fields == {}

            navegador_admin.post(
                pagina(Rol, "change", rol.pk),
                {"nombre_rol": "Otro nombre", "descripcion": "Otra descripción."},
            )
            assert datos_de(rol) == antes

    def test_dar_de_baja_desde_el_admin(self, navegador_admin, cajero, gerente_rol, revocar):
        """[CP-1064]"""
        respuesta = navegador_admin.post(
            pagina(Rol, "changelist"),
            {"action": "dar_de_baja", "_selected_action": [cajero.pk, gerente_rol.pk]},
            follow=True,
        )

        avisos = {str(aviso): aviso.level for aviso in respuesta.context["messages"]}
        assert avisos == {
            "Cajero: dado de baja.": messages.INFO,
            "Gerente: El rol de gerente no se puede dar de baja.": messages.ERROR,
        }
        assert datos_de(cajero)[2] is True
        assert datos_de(gerente_rol)[2] is False
        revocar.assert_called_once_with(cajero)

    def test_busqueda_y_filtro_en_el_admin_de_roles(self, navegador_admin, cajero, repositor):
        """[CP-1065]"""
        lista = pagina(Rol, "changelist")
        for buscado, esperado in (("caj", ["Cajero"]), ("GERENTE", ["Gerente"])):
            respuesta = navegador_admin.get(lista, {"q": buscado})
            assert [str(r) for r in respuesta.context["cl"].result_list] == esperado, buscado

        respuesta = navegador_admin.get(lista, {"baja__exact": "1"})
        assert [str(r) for r in respuesta.context["cl"].result_list] == ["Repositor"]
        respuesta = navegador_admin.get(lista, {"baja__exact": "0"})
        assert sorted(str(r) for r in respuesta.context["cl"].result_list) == [
            "Cajero",
            "Empleado",
            "Gerente",
        ]

        respuesta = navegador_admin.get(lista)
        assert [filtro.field_path for filtro in respuesta.context["cl"].filter_specs] == ["baja"]

    def test_el_admin_no_da_de_baja_el_rol_de_empleado(self, navegador_admin, cajero, revocar):
        """[CP-1064] paso 2"""
        empleado = Rol.objects.get(pk=2)
        respuesta = navegador_admin.post(
            pagina(Rol, "changelist"),
            {"action": "dar_de_baja", "_selected_action": [cajero.pk, empleado.pk]},
            follow=True,
        )

        avisos = {str(aviso): aviso.level for aviso in respuesta.context["messages"]}
        assert avisos == {
            "Cajero: dado de baja.": messages.INFO,
            "Empleado: El rol de empleado no se puede dar de baja.": messages.ERROR,
        }
        assert datos_de(cajero)[2] is True
        assert datos_de(empleado)[2] is False


@pytest.mark.django_db(transaction=True)
class TestAdminRolesSimultaneo:
    def test_la_modificacion_no_reactiva_un_rol_dado_de_baja(self, superusuario, cajero, revocar):
        """[CP-1068]"""
        rol_admin = admin.site._registry[Rol]
        guardar_formulario = rol_admin.save_form

        def otro_usuario_lo_da_de_baja(pedido, formulario, change):
            # Justo antes de guardar, otro usuario, con su propia conexión, lo da
            # de baja (D-514).
            hilo = threading.Thread(target=dar_de_baja_en_otra_conexion, args=(cajero.pk,))
            hilo.start()
            hilo.join(timeout=30)
            return guardar_formulario(pedido, formulario, change)

        navegador = Client(raise_request_exception=False)
        navegador.force_login(superusuario)
        with patch.object(rol_admin, "save_form", otro_usuario_lo_da_de_baja):
            navegador.post(
                pagina(Rol, "change", cajero.pk),
                {"nombre_rol": "Cajero", "descripcion": "Cobra ventas."},
            )

        cajero.refresh_from_db()
        assert (cajero.baja, cajero.descripcion) == (True, "Registra y cobra ventas.")


def dar_de_baja_en_otra_conexion(pk):
    try:
        Rol.objects.get(pk=pk).dar_baja()
    finally:
        connection.close()
