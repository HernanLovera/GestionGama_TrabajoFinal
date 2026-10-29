"""
Pruebas de la baja de un descuento por plazo desde la pantalla de descuentos
(CU-89) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-89, su DSS, los contratos CO-100 y CO-101, sus DSD, RNF-04, RNF-10,
RF-20, RF-21 y las decisiones del autor D-150, D-163, D-167, D-206 a D-210 y D-213.

Las URL se llaman baja_plazo y aplicar_baja_plazo (D-210).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"            la confirmación de la baja
  "dado de baja con éxito" la baja se realizó (CU-89 paso 5)
  "no tiene acceso"        falta el permiso de dar de baja
  "no existe"              el descuento no existe, ya está dado de baja o no es por plazo
  "no se pudo"             falla inesperada
El nombre del descuento aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso de dar de baja se quita ese permiso de
    la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorPlazo, Descuento
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import PERMISOS_PROVISORIOS

URL_PEDIR = "descuentos:baja_plazo"  # el tacho: pide la confirmación
URL_CONFIRMAR = "descuentos:aplicar_baja_plazo"  # "Confirmar": da de baja
URL_DESCUENTOS = "descuentos:descuentos"


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def url(nombre, pk):
    return reverse(nombre, args=[pk])


def pedir_baja(cliente, pk):
    """Presiona el tacho de la fila (pedido de HTMX)."""
    return cliente.get(url(URL_PEDIR, pk), HTTP_HX_REQUEST="true")


def confirmar(cliente, pk):
    """Presiona "Confirmar" en la ventana de la baja (pedido de HTMX)."""
    return cliente.post(url(URL_CONFIRMAR, pk), HTTP_HX_REQUEST="true")


def dado_de_baja(descuento):
    descuento.refresh_from_db()
    return descuento.baja


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver los descuentos y de darlos de baja."""
    return Usuario.objects.create(email="empleado@gama.com", rol="empleado", is_active=True)


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-89)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_baja():
    """El empleado puede ver los descuentos, pero no darlos de baja."""
    with patch.dict(PERMISOS_PROVISORIOS, {"descuentos.baja_descuento_plazo": set()}):
        yield


@pytest.fixture
def anuncios():
    """Oyente de prueba en lugar del módulo de notificaciones (RNF-10, D-79)."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


# ############################################################################
# 11. ACCESO A LA BAJA — CU-89 (precondición), D-208
# ############################################################################


class TestAccesoBajaPlazo:
    @pytest.mark.parametrize("nombre_url, metodo", [(URL_PEDIR, "get"), (URL_CONFIRMAR, "post")])
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, desc_plazo, nombre_url, metodo):
        """[CP-408]"""
        respuesta = getattr(client, metodo)(url(nombre_url, desc_plazo.pk))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_baja_segun_el_permiso(self, request, cliente, desc_plazo, con_permiso):
        """[CP-409]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_baja")

        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS), {"pestana": "plazo"}))

        assert (url(URL_PEDIR, desc_plazo.pk) in contenido) is con_permiso

    def test_sin_el_permiso_de_baja(self, cliente, desc_plazo, sin_permiso_de_baja, anuncios):
        """[CP-410]"""
        respuestas = [pedir_baja(cliente, desc_plazo.pk), confirmar(cliente, desc_plazo.pk)]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        assert not dado_de_baja(desc_plazo)
        assert anuncios == []


# ############################################################################
# 12. BAJA DE DESCUENTO POR PLAZO (PANTALLA) — CU-89, CO-100, CO-101, D-150,
#     D-163, D-206, D-207, D-209
# ############################################################################


class TestBajaPlazo:
    @pytest.mark.parametrize(
        "caso, aviso",
        [
            ("un_producto", "a 1 producto."),
            ("dos", "a 2 productos."),
            ("uno_dado_de_baja", "a 1 producto."),  # solo cuentan los activos (D-213)
        ],
    )
    def test_pedir_la_baja_muestra_la_confirmacion(
        self, cliente, desc_plazo, otro_paquete, anuncios, caso, aviso
    ):
        """[CP-411]"""
        if caso != "un_producto":
            desc_plazo.productos.add(otro_paquete)
        if caso == "uno_dado_de_baja":
            ProductoEmpaquetado.objects.filter(pk=otro_paquete.pk).update(baja=True)

        contenido = pagina(pedir_baja(cliente, desc_plazo.pk))

        assert "está seguro" in contenido
        assert "&quot;verano&quot;" in contenido
        assert f"dejará de aplicarse {aviso}" in contenido
        assert "historial" not in contenido
        assert url(URL_CONFIRMAR, desc_plazo.pk) in contenido  # el botón "Confirmar"
        assert not dado_de_baja(desc_plazo)
        assert anuncios == []

    def test_confirmar_da_de_baja_el_descuento(
        self, cliente, usuario, desc_plazo, paquete, anuncios
    ):
        """[CP-412]"""
        respuesta = confirmar(cliente, desc_plazo.pk)

        # La pantalla de descuentos se recarga (con los filtros que tenía).
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert dado_de_baja(desc_plazo)
        # Baja lógica: el descuento se conserva con sus productos (D-150).
        assert {p.pk for p in desc_plazo.productos.all()} == {paquete.pk}
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Baja de descuento por plazo",
                "detalle": "Verano",
                "exito": True,
                "error": None,
            }
        ]
        recarga = cliente.get(reverse(URL_DESCUENTOS), {"pestana": "plazo"})
        contenido = pagina(recarga)
        mensaje = "descuento &quot;verano&quot; dado de baja con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-descuentos"')
        assert desc_plazo.pk not in {d.pk for d in recarga.context["descuentos"]}

    def test_un_descuento_inactivo_tambien_se_da_de_baja(self, cliente, desc_plazo):
        """[CP-413]"""
        desc_plazo.desactivar()

        confirmar(cliente, desc_plazo.pk)

        assert dado_de_baja(desc_plazo)

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "por_expiracion"])
    @pytest.mark.parametrize("paso", ["pedir", "confirmar"])
    def test_descuento_que_no_se_puede_dar_de_baja(
        self, cliente, desc_plazo, desc_expiracion, anuncios, caso, paso
    ):
        """[CP-414]"""
        if caso == "dado_de_baja":  # por ejemplo, otro usuario lo dio de baja mientras tanto
            Descuento.objects.filter(pk=desc_plazo.pk).update(baja=True)
            pk = desc_plazo.pk
        elif caso == "por_expiracion":
            pk = desc_expiracion.pk
        else:
            pk = 999999

        respuesta = pedir_baja(cliente, pk) if paso == "pedir" else confirmar(cliente, pk)

        assert "no existe" in pagina(respuesta)
        assert "HX-Refresh" not in respuesta.headers
        assert not dado_de_baja(desc_expiracion)
        if caso != "dado_de_baja":
            assert not dado_de_baja(desc_plazo)
        assert anuncios == []

    def test_falla_inesperada_al_dar_de_baja(self, cliente, usuario, desc_plazo, anuncios):
        """[CP-415]"""
        with patch.object(DescPorPlazo, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = confirmar(cliente, desc_plazo.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert not dado_de_baja(desc_plazo)
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Baja de descuento por plazo",
                "detalle": "Verano",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS)))
        assert "no se pudo dar de baja" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-descuentos"')
