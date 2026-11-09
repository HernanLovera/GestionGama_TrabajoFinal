"""
Pruebas de la cancelación de una reserva desde la pestaña de reservas — Gestión
Gama.

Pruebas de integración: cada una usa la pestaña de reservas y la ventana de la
cancelación con el cliente de pruebas de Django, como lo haría el navegador, y
verifica lo que se muestra y lo que queda registrado.

Fuentes: CU-81, CO-93, CO-94, el DSS de CU-81, los DSD de CO-93 y CO-94 y las
decisiones del autor D-348, D-402, D-404 a D-409.

La cancelación tiene una dirección por paso, con la clave de la reserva:
  cancelar_reserva              GET   "Cancelar reserva": la ventana
  aplicar_cancelacion_reserva   POST  "Sí, cancelar": la cancelación
Los nombres de las dos direcciones se definen con estas pruebas.

Las reservas son las de la pestaña (paso 9b), creadas directamente en la base.
La empleada tiene los permisos de ver las ventas y de gestionar las reservas
(D-509, paso 10c: el mismo permiso confirma y cancela); para
quitarle uno, se quita del rol en la respuesta provisoria de los permisos. La
reposición automática se simula (D-43).
"""

import re
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse

from apps.inventario.models import Producto
from apps.usuarios.servicios import PERMISOS_PROVISORIOS
from apps.ventas.models import Reserva

from .test_vistas_reservas import codigos, filas, opciones_de_estado, pagina, pedir, texto, visible

NO_EXISTE = 999999
VENTANA = "cancelar_reserva"
APLICAR = "aplicar_cancelacion_reserva"
SIN_PERMISO = {"ventas.gestionar_reservas": {"gerente"}}


# ---------------------------------------------------------------------------- ayudas


def direccion(nombre, clave):
    return reverse(f"ventas:{nombre}", args=[clave])


def abrir(navegador, clave):
    """El botón "Cancelar reserva": pide la ventana de la cancelación."""
    return navegador.get(direccion(VENTANA, clave), HTTP_HX_REQUEST="true")


def aplicar(navegador, clave):
    """El botón "Sí, cancelar": pide la cancelación."""
    return navegador.post(direccion(APLICAR, clave), HTTP_HX_REQUEST="true")


def es_la_ventana_de_cancelacion(respuesta):
    return "está seguro de que quiere cancelar la reserva" in texto(respuesta)


def estado(reserva):
    return Reserva.objects.get(pk=reserva.pk).estado


def todas():
    """Las reservas y sus items, leídos de la base."""
    return [
        (
            Reserva.objects.filter(pk=reserva.pk).values().get(),
            list(reserva.items.order_by("pk").values()),
        )
        for reserva in Reserva.objects.order_by("pk")
    ]


def resumen(anuncios):
    return [(a["usuario"], a["operacion"], a["detalle"], a["exito"]) for a in anuncios]


def botones(renglon):
    """Los botones de una fila de la tabla, con su texto visible."""
    return {
        visible(boton): boton for boton in re.findall(r"<button[^>]*>.*?</button>", renglon, re.S)
    }


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def reposicion():
    with patch("apps.inventario.models.iniciar_reposicion_automatica"):
        yield


@pytest.fixture
def reservas(reservas_de_pantalla):
    return reservas_de_pantalla


# ############################################################################
# 12. CANCELAR UNA RESERVA — CU-81, D-405 a D-409
# ############################################################################


class TestElBotonDeCancelar:
    def test_las_direcciones(self, reservas):
        """[CP-797] y [CP-798]: las direcciones de la ventana y de la cancelación"""
        pk = reservas.primera.pk

        assert direccion(VENTANA, pk) == f"/ventas/reservas/{pk}/cancelar/"
        assert direccion(APLICAR, pk) == f"/ventas/reservas/{pk}/cancelar/aplicar/"

    def test_en_las_pendientes_y_segun_el_permiso(self, navegador, reservas):
        """[CP-797]"""
        respuesta = pedir(navegador)
        renglones = dict(zip(codigos(respuesta), filas(respuesta)))

        for reserva in (reservas.cuarta, reservas.primera):
            de_la_fila = botones(renglones[reserva.cod_reserva])
            assert set(de_la_fila) == {
                "confirmar",
                "cancelar reserva",
                f"ver productos ({reserva.items.count()})",
            }, reserva.cod_reserva
            assert f'hx-get="{direccion(VENTANA, reserva.pk)}"' in de_la_fila["cancelar reserva"]
            # Paso 10c: "Confirmar" pide la ventana de la confirmación.
            assert (
                f'hx-get="{direccion("confirmar_reserva", reserva.pk)}"' in de_la_fila["confirmar"]
            )
        for reserva in (reservas.tercera, reservas.segunda):
            renglon = renglones[reserva.cod_reserva]
            assert botones(renglon).keys() <= {f"ver productos ({reserva.items.count()})"}
            assert visible(renglon).endswith("—"), reserva.cod_reserva
            assert not re.search(r"/ventas/reservas/\d+/cancelar/", renglon)

        with patch.dict(PERMISOS_PROVISORIOS, SIN_PERMISO):
            respuesta = pedir(navegador)
        renglones = dict(zip(codigos(respuesta), filas(respuesta)))

        assert "cancelar reserva" not in pagina(respuesta)
        assert not re.search(r"/ventas/reservas/\d+/cancelar/", pagina(respuesta))
        # Sin el permiso de gestionar las reservas, tampoco "Confirmar" (D-509).
        assert not re.search(r"/ventas/reservas/\d+/confirmar/", pagina(respuesta))
        for reserva in (reservas.cuarta, reservas.primera, reservas.tercera, reservas.segunda):
            renglon = renglones[reserva.cod_reserva]
            assert "confirmar" not in botones(renglon), reserva.cod_reserva
            assert visible(renglon).endswith("—"), reserva.cod_reserva


class TestLaVentanaDeCancelacion:
    def test_datos_productos_y_pregunta(self, navegador, reservas, anuncios):
        """[CP-798]"""
        antes = todas()

        respuesta = abrir(navegador, reservas.cuarta.pk)
        contenido, lo_visible = pagina(respuesta), texto(respuesta)

        assert all(
            dato in lo_visible
            for dato in (
                "datos de la reserva",
                "rva-00000004",
                "05/11/2026 11:00",
                "pendiente",
                "luis acosta",
                "lista de productos",
                "tornillo 6 mm tor001 1 $ 224,00 20 % $ 179,20",
                "bolsa de cemento 25 kg - a granel cem001f 1 $ 89,60 — $ 89,60",
                "$ 313,60",
                "− $ 44,80",
                "¿está seguro de que quiere cancelar la reserva rva-00000004? "
                "la reserva quedará anulada y no se puede deshacer.",
                "sí, cancelar",
                "volver",
            )
        )
        assert re.search(r"precio total \$ 268,80", lo_visible)
        # Los productos, en el orden en que se reservaron.
        assert lo_visible.index("tornillo 6 mm tor001") < lo_visible.index("bolsa de cemento 25 kg")

        # "Sí, cancelar" envía con POST y el token la cancelación de esta reserva.
        assert f'hx-post="{direccion(APLICAR, reservas.cuarta.pk)}"' in contenido
        assert 'name="csrfmiddlewaretoken"' in contenido
        assert "hx-get" not in contenido

        # "Volver" y la cruz solo cierran, sin pedir nada al servidor.
        for cerrar in (
            re.search(r"<button[^>]*>\s*volver\s*</button>", contenido).group(),
            re.search(r'<button[^>]*aria-label="cerrar"[^>]*>', contenido).group(),
        ):
            assert "cerrarmodal()" in cerrar
            assert "hx-" not in cerrar
            assert 'type="submit"' not in cerrar

        assert todas() == antes
        assert anuncios == []

    @pytest.mark.parametrize(
        "caso, aviso",
        [
            ("anulada", "la reserva ya está anulada."),
            ("confirmada", "la reserva ya fue confirmada."),
            ("no_existe", "la reserva no existe."),
        ],
    )
    def test_una_reserva_que_no_se_puede_cancelar(self, navegador, reservas, anuncios, caso, aviso):
        """[CP-799]"""
        clave = {
            "anulada": reservas.tercera.pk,
            "confirmada": reservas.segunda.pk,
            "no_existe": NO_EXISTE,
        }[caso]
        antes = todas()

        respuesta = abrir(navegador, clave)

        assert aviso in texto(respuesta)
        assert not es_la_ventana_de_cancelacion(respuesta)
        assert todas() == antes
        assert anuncios == []


class TestCancelar:
    def test_cancelar_una_reserva(self, navegador, ana, reservas, anuncios):
        """[CP-800]"""
        assert codigos(pedir(navegador, estado="Pendiente")) == ["RVA-00000004", "RVA-00000001"]
        items = list(reservas.primera.items.order_by("pk").values())
        stock = Producto.objects.get(cod_producto="TOR001").cant_stock

        respuesta = aplicar(navegador, reservas.primera.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert resumen(anuncios) == [(ana, "Cancelación de reserva", "RVA-00000001", True)]

        recargada = pedir(navegador, estado="Pendiente")
        assert "reserva rva-00000001 cancelada con éxito." in texto(recargada)
        assert codigos(recargada) == ["RVA-00000004"]
        assert recargada.context["total_resultados"] == 1
        assert [valor for valor, _, elegida in opciones_de_estado(recargada) if elegida] == [
            "pendiente"
        ]

        reserva = Reserva.objects.get(pk=reservas.primera.pk)
        assert (
            reserva.estado,
            reserva.cliente_id,
            reserva.fecha_hora,
            reserva.subtotal,
            reserva.descuento_total,
            reserva.precio_total,
        ) == (
            "Anulada",
            reservas.juan.pk,
            reservas.primera.fecha_hora,
            reservas.primera.subtotal,
            reservas.primera.descuento_total,
            reservas.primera.precio_total,
        )
        assert str(reserva.precio_total) == "358.40"
        assert list(reserva.items.order_by("pk").values()) == items
        assert Producto.objects.get(cod_producto="TOR001").cant_stock == stock

    @pytest.mark.parametrize(
        "caso, aviso",
        [
            ("anulada", "la reserva ya está anulada."),
            ("confirmada", "la reserva ya fue confirmada."),
            ("no_existe", "la reserva no existe."),
        ],
    )
    def test_una_reserva_que_no_se_puede_cancelar(self, navegador, reservas, anuncios, caso, aviso):
        """[CP-801] pasos 1 a 3"""
        clave = {
            "anulada": reservas.tercera.pk,
            "confirmada": reservas.segunda.pk,
            "no_existe": NO_EXISTE,
        }[caso]
        antes = todas()

        respuesta = aplicar(navegador, clave)

        assert aviso in texto(respuesta)
        assert "HX-Refresh" not in respuesta.headers
        assert not es_la_ventana_de_cancelacion(respuesta)
        assert todas() == antes
        assert anuncios == []

    def test_enviada_dos_veces(self, navegador, ana, reservas, anuncios):
        """[CP-801] paso 4"""
        assert aplicar(navegador, reservas.primera.pk).headers.get("HX-Refresh") == "true"
        antes = todas()

        respuesta = aplicar(navegador, reservas.primera.pk)

        assert "la reserva ya está anulada." in texto(respuesta)
        assert "HX-Refresh" not in respuesta.headers
        assert todas() == antes
        assert estado(reservas.primera) == "Anulada"
        assert resumen(anuncios) == [(ana, "Cancelación de reserva", "RVA-00000001", True)]

    @pytest.mark.parametrize(
        "cambio, aviso, queda",
        [
            ("cancelada", "la reserva ya está anulada.", "Anulada"),
            ("confirmada", "la reserva ya fue confirmada.", "Confirmada"),
        ],
    )
    def test_cambia_entre_el_control_y_la_cancelacion(
        self, navegador, reservas, anuncios, cambio, aviso, queda
    ):
        """[CP-802]"""
        reserva = reservas.primera if cambio == "cancelada" else reservas.cuarta
        cancelar_original = Reserva.cancelar

        def otro_usuario_cambia_antes(esta, *argumentos, **opciones):
            # La pantalla ya controló que se podía cancelar: otro usuario la
            # cancela o la confirma justo antes de que esta cancelación la bloquee.
            if cambio == "cancelada":
                cancelar_original(Reserva.objects.get(pk=esta.pk))
            else:
                Reserva.objects.filter(pk=esta.pk).update(estado="Confirmada")
            return cancelar_original(esta, *argumentos, **opciones)

        with patch.object(Reserva, "cancelar", otro_usuario_cambia_antes):
            respuesta = aplicar(navegador, reserva.pk)

        assert aviso in texto(respuesta)
        assert "HX-Refresh" not in respuesta.headers
        assert not es_la_ventana_de_cancelacion(respuesta)
        assert estado(reserva) == queda
        assert anuncios == []


class TestAccesoALaCancelacion:
    def test_sin_sesion(self, reservas, anuncios):
        """[CP-803] paso 1"""
        anonimo = Client()
        pk = reservas.primera.pk
        comunes = [anonimo.get(direccion(VENTANA, pk)), anonimo.post(direccion(APLICAR, pk))]
        de_htmx = [
            anonimo.get(direccion(VENTANA, pk), HTTP_HX_REQUEST="true"),
            anonimo.post(direccion(APLICAR, pk), HTTP_HX_REQUEST="true"),
        ]

        for respuesta in comunes:
            assert respuesta.status_code == 302
            assert respuesta.url.startswith(reverse("usuarios:login"))
        for respuesta in de_htmx:
            assert respuesta.headers.get("HX-Redirect", "").startswith(reverse("usuarios:login"))
        assert estado(reservas.primera) == "Pendiente"
        assert anuncios == []

    def test_sin_el_permiso_de_cancelar(self, navegador, reservas, anuncios):
        """[CP-803] paso 2"""
        with patch.dict(PERMISOS_PROVISORIOS, SIN_PERMISO):
            respuestas = [
                abrir(navegador, reservas.primera.pk),
                aplicar(navegador, reservas.primera.pk),
            ]

        for respuesta in respuestas:
            lo_visible = texto(respuesta)
            assert "no tiene acceso para gestionar reservas." in lo_visible
            assert "HX-Refresh" not in respuesta.headers
            for oculto in ("rva-00000001", "juan pérez", "tornillo 6 mm"):
                assert oculto not in lo_visible
        assert estado(reservas.primera) == "Pendiente"
        assert anuncios == []

    def test_otro_metodo(self, navegador, reservas, anuncios):
        """[CP-803] paso 3"""
        ventana = direccion(VENTANA, reservas.primera.pk)
        cancelacion = direccion(APLICAR, reservas.primera.pk)

        respuestas = [
            navegador.post(ventana),
            navegador.put(ventana),
            navegador.get(cancelacion),
            navegador.put(cancelacion),
        ]

        assert [respuesta.status_code for respuesta in respuestas] == [405] * 4
        assert estado(reservas.primera) == "Pendiente"
        assert anuncios == []

    def test_sin_el_token(self, ana, reservas, anuncios):
        """[CP-803] paso 4"""
        con_control = Client(enforce_csrf_checks=True)
        con_control.force_login(ana)

        respuesta = con_control.post(direccion(APLICAR, reservas.primera.pk))

        assert respuesta.status_code == 403
        assert estado(reservas.primera) == "Pendiente"
        assert anuncios == []


class TestFallaAlCancelar:
    def test_una_falla_inesperada(self, navegador, ana, reservas, anuncios):
        """[CP-804]"""
        with patch.object(Reserva, "save", side_effect=RuntimeError("La base no responde")):
            respuesta = aplicar(navegador, reservas.primera.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert resumen(anuncios) == [(ana, "Cancelación de reserva", "RVA-00000001", False)]
        assert "no se pudo cancelar la reserva. intente nuevamente." in texto(pedir(navegador))
        assert estado(reservas.primera) == "Pendiente"
