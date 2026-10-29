"""
Pruebas de la baja de un descuento por expiración desde la pantalla de descuentos
(CU-93, secuencia alternativa 1) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-93, RNF-05, RNF-10, RF-20, RF-21 y las decisiones del autor D-150,
D-163, D-167, D-169, D-207, D-228 y D-269 a D-274. La baja manual no tiene
contrato ni DSD propios: sigue la baja por plazo (D-206 a D-210). La baja
automática, al dar de baja el producto, es DEP-04 (paso 2).

Del código existente se toma solo el nombre de la URL de la pantalla de
descuentos. Las URL de la baja son las acordadas (D-274).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"                  la confirmación de la baja
  "dado de baja con éxito"       la baja se realizó
  "no tiene acceso"              falta el permiso de dar de baja
  "no existe"                    el descuento no existe, ya está dado de baja o no
                                 es por expiración
  "no se pudo"                   falla inesperada
El nombre del descuento o del producto aparece entre comillas en esos mensajes (en
el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso de dar de baja se quita ese permiso de
    la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, Descuento
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import PERMISOS_PROVISORIOS

URL_PEDIR = "descuentos:baja_expiracion"  # el tacho: pide la confirmación
URL_CONFIRMAR = "descuentos:aplicar_baja_expiracion"  # "Confirmar": da de baja
URL_DESCUENTOS = "descuentos:descuentos"
URL_ALTA_MANUAL = "descuentos:agregar_expiracion"  # "Agregar desc." de la pestaña
URL_CONFIRMAR_ALTA = "descuentos:aplicar_expiracion"  # "Confirmar" del alta manual


# ---------------------------------------------------------------------------- ayudas


def en(dias):
    """La fecha dentro de `dias` días desde hoy."""
    return timezone.localdate() + timedelta(days=dias)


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


def guardados(descuento):
    """Los lotes guardados del descuento, como (cantidad, fecha)."""
    return [(lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.lotes.all()]


def pestana_expiracion(cliente):
    return cliente.get(reverse(URL_DESCUENTOS), {"pestana": "expiracion"})


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver los descuentos y de darlos de baja."""
    return Usuario.objects.create(email="empleado@gama.com", rol="empleado", is_active=True)


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_baja():
    """El empleado conserva el permiso de ver los descuentos, pero no el de dar de baja."""
    with patch.dict(PERMISOS_PROVISORIOS, {"descuentos.baja_descuento_expiracion": set()}):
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


@pytest.fixture
def con_lotes(desc_expiracion):
    """
    "Vencimiento latex" (25 %, 10 días) de LAT004 (stock 30), con lotes de 10 (vence
    en 5 días, dentro de la anticipación: está Activo) y 20 (en 60).
    """
    desc_expiracion.asociar_lotes([(Decimal("10"), en(5)), (Decimal("20"), en(60))])
    return desc_expiracion


# ############################################################################
# 20. BAJA DE DESCUENTO POR EXPIRACIÓN — CU-93, RNF-05, D-269 a D-274
# ############################################################################


class TestAccesoBajaExpiracion:
    @pytest.mark.parametrize("nombre_url, metodo", [(URL_PEDIR, "get"), (URL_CONFIRMAR, "post")])
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, desc_expiracion, nombre_url, metodo):
        """[CP-511]"""
        respuesta = getattr(client, metodo)(url(nombre_url, desc_expiracion.pk))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_baja_segun_el_permiso(self, request, cliente, desc_expiracion, con_permiso):
        """[CP-512]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_baja")

        contenido = pagina(pestana_expiracion(cliente))

        assert (url(URL_PEDIR, desc_expiracion.pk) in contenido) is con_permiso

    def test_sin_el_permiso_de_baja(self, cliente, desc_expiracion, sin_permiso_de_baja, anuncios):
        """[CP-513]"""
        respuestas = [
            pedir_baja(cliente, desc_expiracion.pk),
            confirmar(cliente, desc_expiracion.pk),
        ]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        assert not dado_de_baja(desc_expiracion)
        assert anuncios == []


class TestBajaExpiracion:
    def test_pedir_la_baja_muestra_la_confirmacion(self, cliente, con_lotes, anuncios):
        """[CP-514]"""
        contenido = pagina(pedir_baja(cliente, con_lotes.pk))

        assert (
            "está seguro de que quiere dar de baja el descuento &quot;vencimiento latex&quot;"
            in (contenido)
        )
        assert "dejará de aplicarse a &quot;latex interior 4 l&quot;" in contenido
        # Sin "eliminar" (D-207), sin el historial y sin advertir sobre los lotes, que
        # se conservan.
        assert "eliminar" not in contenido
        assert "historial" not in contenido
        assert "lote" not in contenido
        assert url(URL_CONFIRMAR, con_lotes.pk) in contenido  # el botón "Confirmar"
        assert not dado_de_baja(con_lotes)
        assert anuncios == []

    def test_confirmar_da_de_baja_el_descuento(
        self, cliente, usuario, con_lotes, paquete_expirable, anuncios
    ):
        """[CP-515]"""
        respuesta = confirmar(cliente, con_lotes.pk)

        # La pantalla de descuentos se recarga (con los filtros que tenía).
        assert respuesta.headers.get("HX-Refresh") == "true"
        assert dado_de_baja(con_lotes)
        # Baja lógica: se conservan los lotes, y el stock del producto no cambia.
        assert guardados(con_lotes) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]
        paquete_expirable.refresh_from_db()
        assert paquete_expirable.cant_stock == Decimal("30")
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Baja de descuento por expiración",
                "detalle": "Vencimiento latex",
                "exito": True,
                "error": None,
            }
        ]
        recarga = pestana_expiracion(cliente)
        contenido = pagina(recarga)
        mensaje = "descuento &quot;vencimiento latex&quot; dado de baja con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-descuentos"')
        assert con_lotes.pk not in {d.pk for d in recarga.context["descuentos"]}

    def test_un_descuento_inactivo_tambien_se_da_de_baja(self, cliente, desc_expiracion):
        """[CP-516]"""
        assert desc_expiracion.estado_desc == Descuento.EstadoDescuento.INACTIVO  # sin lotes

        confirmar(cliente, desc_expiracion.pk)

        assert dado_de_baja(desc_expiracion)

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "por_plazo"])
    @pytest.mark.parametrize("nombre_url", [URL_PEDIR, URL_CONFIRMAR])
    def test_descuento_que_no_se_puede_dar_de_baja(
        self, cliente, desc_expiracion, desc_plazo, anuncios, caso, nombre_url
    ):
        """[CP-517]"""
        pk = {
            "inexistente": 999999,
            "dado_de_baja": desc_expiracion.pk,
            "por_plazo": desc_plazo.pk,
        }[caso]
        if caso == "dado_de_baja":
            Descuento.objects.filter(pk=desc_expiracion.pk).update(baja=True)

        if nombre_url == URL_PEDIR:
            respuesta = pedir_baja(cliente, pk)
        else:
            respuesta = confirmar(cliente, pk)

        assert "no existe" in pagina(respuesta)
        assert not dado_de_baja(desc_plazo)
        assert anuncios == []

    def test_falla_inesperada_al_dar_de_baja(self, cliente, usuario, con_lotes, anuncios):
        """[CP-518]"""
        with patch.object(DescPorExpiracion, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = confirmar(cliente, con_lotes.pk)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert not dado_de_baja(con_lotes)
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Baja de descuento por expiración",
                "detalle": "Vencimiento latex",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pagina(pestana_expiracion(cliente))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-descuentos"')

    def test_despues_de_la_baja_sus_lotes_no_cuentan(self, cliente, con_lotes, paquete_expirable):
        """[CP-519]"""
        confirmar(cliente, con_lotes.pk)

        # El producto se vuelve a ofrecer en el alta manual (D-228).
        alta = cliente.get(reverse(URL_ALTA_MANUAL), HTTP_HX_REQUEST="true")
        opciones = [
            str(texto) for valor, texto in alta.context["form"].fields["producto"].choices if valor
        ]
        assert "Latex interior 4 L (LAT004)" in opciones

        # El descuento nuevo empieza sin lotes: los del dado de baja no cuentan y la
        # carga pide las 30 unidades.
        respuesta = cliente.post(
            reverse(URL_CONFIRMAR_ALTA),
            {
                "producto": paquete_expirable.pk,
                "nombre_desc": "Vencimiento latex nuevo",
                "porcentaje_desc": "15",
                "dias_anticipacion": "7",
            },
            HTTP_HX_REQUEST="true",
        )
        nuevo = DescPorExpiracion.objects.get(producto=paquete_expirable, baja=False)
        assert not nuevo.lotes.exists()
        carga = pagina(cliente.get(respuesta.url, HTTP_HX_REQUEST="true"))
        assert "cargue las 30 unidades restantes para continuar" in carga
        # Los lotes del dado de baja siguen guardados, sin cambios.
        assert guardados(con_lotes) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]
        assert ProductoEmpaquetado.objects.get(pk=paquete_expirable.pk).cant_stock == Decimal("30")
