"""
Pruebas de la pantalla de modificación del umbral mínimo (CU-26) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base, lo que se anuncia para las notificaciones y
el aviso a proveedores para iniciar la reposición.

Fuentes: CU-26, los contratos CO-30 y CO-31, el DSD de CO-31, RF-01, RF-03, RF-20,
RF-21, RNF-10 y las decisiones del autor D-41, D-64, D-70 y D-115 a D-119.

Del código existente se toman solo los nombres de las URL (editar_umbral,
confirmar_umbral, aplicar_umbral), el dato "form" que la pantalla entrega a la
plantilla (D-89) y el punto de contacto con proveedores
(iniciar_reposicion_automatica, DEP-05). Las URL de "Cancelar" (volver_umbral) y de
la respuesta "Sí" a la pregunta por la reposición (iniciar_reposicion_desde_umbral)
son las acordadas (D-115, D-117).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"           la confirmación del cambio (D-115)
  "desea iniciar la reposición"  la pregunta por la reposición (CU-26 paso 6)
  "éxito"                 el umbral se modificó (CU-26 paso 7)
  "no tiene acceso"       falta el permiso de modificar productos (D-116)
  "no existe"             el producto no existe, está dado de baja o es un fraccionado
  "no se pudo"            falla inesperada (D-118)
El nombre del producto aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos (DEP-08): para un usuario sin el permiso de modificar productos se quita
    ese permiso de la respuesta provisoria de permisos;
  - proveedores (DEP-05): iniciar_reposicion_automatica, solo para su falla (CP-227);
    en las demás pruebas es la real (D-1043);
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

import html
import re
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.proveedores.models import Consulta
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

from .test_models import proveedor_con, reposiciones

URL_FORMULARIO = "inventario:editar_umbral"
URL_GUARDAR = "inventario:confirmar_umbral"  # "Guardar": pide la confirmación
URL_CANCELAR = "inventario:volver_umbral"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "inventario:aplicar_umbral"  # "Confirmar": guarda
URL_REPONER = "inventario:iniciar_reposicion_desde_umbral"  # "Sí" a la pregunta por la reposición
URL_INVENTARIO = "inventario:inventario"
REPOSICION = "apps.inventario.views.umbral.iniciar_reposicion_automatica"  # DEP-05
URLS_POST = [URL_GUARDAR, URL_CANCELAR, URL_CONFIRMAR, URL_REPONER]


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def url(nombre, producto):
    return reverse(nombre, args=[producto.pk])


def enviar(cliente, nombre, producto, umbral=None):
    """Envía el pedido desde la pantalla (HTMX, sin recargar), con el umbral si corresponde."""
    datos = {} if umbral is None else {"umbral_minimo": umbral}
    return cliente.post(url(nombre, producto), datos, HTTP_HX_REQUEST="true")


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de modificar productos (D-116)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-26)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_modificar(usuario):
    """El empleado conserva el permiso de ver el inventario, pero no el de modificar (DEP-08)."""
    usuario.roles.set([rol_sin_permiso("inventario.modificar_producto")])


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
# 13. MODIFICACIÓN DEL UMBRAL MÍNIMO (PANTALLA) — CU-26, CO-30, CO-31, D-41, D-64,
#     D-70, D-115 a D-119
# ############################################################################


class TestAccesoUmbral:
    @pytest.mark.parametrize(
        "nombre_url, metodo",
        [(URL_FORMULARIO, "get")] + [(nombre, "post") for nombre in URLS_POST],
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, paquete, nombre_url, metodo):
        """[CP-217]"""
        respuesta = getattr(client, metodo)(url(nombre_url, paquete))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_del_umbral_segun_el_permiso(self, request, cliente, paquete, con_permiso):
        """[CP-218]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_modificar")

        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        assert (url(URL_FORMULARIO, paquete) in contenido) is con_permiso

    def test_sin_el_permiso_de_modificar(
        self, cliente, paquete, sin_permiso_de_modificar, anuncios
    ):
        """[CP-219]"""
        respuestas = [cliente.get(url(URL_FORMULARIO, paquete), HTTP_HX_REQUEST="true")]
        respuestas += [enviar(cliente, nombre, paquete, "50") for nombre in URLS_POST]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == []
        assert reposiciones(anuncios) == []


class TestModificarUmbral:
    def test_formulario_con_el_umbral_vigente(self, cliente, paquete):
        """[CP-220]"""
        form = cliente.get(url(URL_FORMULARIO, paquete), HTTP_HX_REQUEST="true").context["form"]

        assert set(form.fields) == {"umbral_minimo"}
        assert str(form["umbral_minimo"].value()) == "10"

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "fraccionado"])
    @pytest.mark.parametrize(
        "nombre_url", [URL_FORMULARIO, URL_GUARDAR, URL_CONFIRMAR, URL_REPONER]
    )
    def test_producto_inexistente_dado_de_baja_o_fraccionado(
        self, request, cliente, paquete, anuncios, caso, nombre_url
    ):
        """[CP-221]"""
        if caso == "inexistente":
            pk = 999999
        elif caso == "dado_de_baja":
            ProductoEmpaquetado.objects.filter(pk=paquete.pk).update(baja=True)
            pk = paquete.pk
        else:
            pk = request.getfixturevalue("fraccionado").pk

        if nombre_url == URL_FORMULARIO:
            respuesta = cliente.get(reverse(nombre_url, args=[pk]), HTTP_HX_REQUEST="true")
        else:
            respuesta = cliente.post(
                reverse(nombre_url, args=[pk]), {"umbral_minimo": "50"}, HTTP_HX_REQUEST="true"
            )

        assert "no existe" in pagina(respuesta)
        assert anuncios == []
        assert reposiciones(anuncios) == []

    def test_guardar_pide_confirmacion_sin_modificar(self, cliente, paquete, anuncios):
        """[CP-222]"""
        contenido = pagina(enviar(cliente, URL_GUARDAR, paquete, "25"))

        assert "está seguro" in contenido
        assert "&quot;caja de tornillos 6x40&quot;" in contenido
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == []

    def test_cancelar_vuelve_al_formulario_con_el_valor(self, cliente, paquete):
        """[CP-223]"""
        respuesta = enviar(cliente, URL_CANCELAR, paquete, "25")

        assert str(respuesta.context["form"]["umbral_minimo"].value()) == "25"
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10

    # Stock 40: con umbral 30 queda por encima, y con 40 queda igual (el límite: igual al
    # umbral todavía es "Stock ideal", D-11). En los dos casos no hay pregunta.
    @pytest.mark.parametrize("umbral", ["30", "40"])
    def test_confirmar_sin_quedar_por_debajo_del_umbral(
        self, cliente, usuario, paquete, anuncios, umbral
    ):
        """[CP-224]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, umbral)

        # No hay pregunta: se recarga la pantalla.
        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == int(umbral)
        assert paquete.estado_stock == "Stock ideal"
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de umbral mínimo",
                "detalle": "Caja de tornillos 6x40",
                "exito": True,
                "error": None,
            }
        ]
        assert reposiciones(anuncios) == []
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        mensaje = "umbral mínimo de &quot;caja de tornillos 6x40&quot; modificado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')

    def test_confirmar_quedando_por_debajo_pregunta_por_la_reposicion(
        self, cliente, usuario, paquete, anuncios
    ):
        """[CP-225]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "50")  # stock 40 < 50

        # El umbral queda guardado y el modal pregunta (todavía no recarga).
        assert "HX-Refresh" not in respuesta.headers
        contenido = pagina(respuesta)
        assert "desea iniciar la reposición" in contenido
        assert "&quot;caja de tornillos 6x40&quot;" in contenido
        assert url(URL_REPONER, paquete) in contenido  # el botón "Sí"
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 50
        assert paquete.estado_stock == "Stock bajo"
        assert len(anuncios) == 1 and anuncios[0]["exito"] is True
        assert reposiciones(anuncios) == []
        # Con "No", la pantalla se recarga y muestra el mensaje de éxito.
        assert "modificado con éxito" in pagina(cliente.get(reverse(URL_INVENTARIO)))

    def test_si_inicia_la_reposicion_y_recarga(
        self, cliente, paquete, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-226]"""
        perez = proveedor_con(paquete)
        enviar(cliente, URL_CONFIRMAR, paquete, "50")

        with django_capture_on_commit_callbacks(execute=True):
            respuesta = enviar(cliente, URL_REPONER, paquete)

        assert respuesta.headers.get("HX-Refresh") == "true"
        # La consulta automática real, a Pérez, por la cantidad de reposición.
        consulta = Consulta.objects.get()
        assert [(r.proveedor, r.items.get().producto) for r in consulta.respuestas.all()] == [
            (perez, paquete)
        ]
        # El umbral se anunció al confirmarlo; ahora, solo la reposición.
        assert [a["operacion"] for a in anuncios] == [
            "Modificación de umbral mínimo",
            "Reposición automática",
        ]
        assert "modificado con éxito" in pagina(cliente.get(reverse(URL_INVENTARIO)))

    def test_si_falla_el_aviso_a_proveedores_el_umbral_se_mantiene(self, cliente, paquete):
        """[CP-227]"""
        enviar(cliente, URL_CONFIRMAR, paquete, "50")

        # Proveedores falla: se simula, porque con el módulo real no se puede provocar.
        with patch(REPOSICION, side_effect=RuntimeError("proveedores no responde")):
            respuesta = enviar(cliente, URL_REPONER, paquete)

        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 50
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "modificado con éxito" in contenido
        assert "no se pudo" not in contenido  # la falla la notifica proveedores

    @pytest.mark.parametrize("umbral", ["", "2.5", "-1", "diez"])
    def test_un_umbral_invalido_se_informa_en_su_campo(self, cliente, paquete, anuncios, umbral):
        """[CP-228]"""
        respuesta = enviar(cliente, URL_GUARDAR, paquete, umbral)

        assert "umbral_minimo" in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == []

    def test_el_umbral_cero_es_valido(self, cliente, paquete):
        """[CP-229]"""
        assert "está seguro" in pagina(enviar(cliente, URL_GUARDAR, paquete, "0"))

        enviar(cliente, URL_CONFIRMAR, paquete, "0")

        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 0

    def test_al_confirmar_un_valor_invalido(self, cliente, paquete, anuncios):
        """[CP-230]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "-5")

        assert "HX-Refresh" not in respuesta.headers
        assert "umbral_minimo" in errores(respuesta)
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == []

    def test_falla_inesperada_al_modificar_el_umbral(self, cliente, usuario, paquete, anuncios):
        """[CP-231]"""
        with patch.object(
            ProductoEmpaquetado, "save", side_effect=DatabaseError("conexión perdida")
        ):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "50")

        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de umbral mínimo",
                "detalle": "Caja de tornillos 6x40",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert reposiciones(anuncios) == []
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-productos"')


# ############################################################################
# 14. INTEGRACIÓN CON PROVEEDORES (omitida hasta implementarlo) — D-52
# ############################################################################


class TestIntegracionReposicionDesdeUmbral:
    def test_si_inicia_una_consulta_de_reposicion(
        self, cliente, paquete, django_capture_on_commit_callbacks
    ):
        """[CP-232]"""
        from apps.proveedores.models import CatalogoPrecios, Consulta, ItemConsulta, Proveedor

        perez = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
        CatalogoPrecios.objects.create(proveedor=perez).items.create(
            cod_prod_prov="T-40",
            nombre_producto="Tornillos 6x40",
            cod_producto=paquete.cod_producto,
            precio_compra=Decimal("900.00"),
        )

        enviar(cliente, URL_CONFIRMAR, paquete, "50")
        with django_capture_on_commit_callbacks(execute=True):
            enviar(cliente, URL_REPONER, paquete)

        # Una consulta automática pendiente, a Pérez, por su cantidad de reposición.
        consulta = Consulta.objects.get()
        assert (consulta.es_automatica, consulta.estado) == (True, "Pendiente")
        assert list(
            ItemConsulta.objects.values_list(
                "respuesta__proveedor__nombre_proveedor",
                "producto__cod_producto",
                "cant_solicitada",
            )
        ) == [("Distribuidora Pérez S.R.L.", "TOR001", 20)]


# ############################################################################
# 23. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-418, D-420, D-421
# ############################################################################


def ocultos(respuesta):
    """
    Los datos que la confirmación reenvía ocultos hasta "Confirmar", leídos del
    HTML, como {nombre: [valores]} (sin el token de seguridad).
    """
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)">', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados.setdefault(nombre, []).append(html.unescape(valor))
    return encontrados


class TestDatosControladosUmbral:
    def test_cancelar_con_el_valor_validado(self, cliente, paquete, anuncios):
        """[CP-819] paso 1"""
        respuesta = enviar(cliente, URL_CANCELAR, paquete, "025")

        form = respuesta.context["form"]
        assert not form.errors
        assert str(form["umbral_minimo"].value()) == "25"
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == []

    @pytest.mark.parametrize("umbral", ["abc", "-1"])
    def test_cancelar_con_un_valor_alterado(self, cliente, paquete, anuncios, umbral):
        """[CP-819] paso 2"""
        respuesta = enviar(cliente, URL_CANCELAR, paquete, umbral)

        assert set(errores(respuesta)) == {"umbral_minimo"}
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == []

    def test_la_confirmacion_lleva_el_valor_validado(self, cliente, paquete, anuncios):
        """[CP-823] paso 3"""
        respuesta = enviar(cliente, URL_GUARDAR, paquete, "025")

        assert "está seguro" in pagina(respuesta)
        assert ocultos(respuesta) == {"umbral_minimo": ["25"]}
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == []


# ############################################################################
# 24. MODIFICACIONES DE UN PRODUCTO DADO DE BAJA MIENTRAS TANTO — CU-26;
#     D-531, D-535
# ############################################################################


class TestUmbralDeUnProductoDadoDeBaja:
    def test_al_confirmar_el_producto_se_dio_de_baja(self, cliente, paquete_fraccionable, anuncios):
        """[CP-1030]"""
        paquete = paquete_fraccionable
        no_se_puede = "No se puede modificar: el producto está dado de baja."
        original = ProductoEmpaquetado.modificar_umbral

        def otro_usuario_primero(producto, umbral_minimo):
            # Justo antes de guardar, otro usuario lo da de baja con su fraccionado (D-514).
            Producto.objects.filter(pk__in=[paquete.pk, paquete.producto_fraccionado.pk]).update(
                baja=True
            )
            return original(producto, umbral_minimo)

        with patch.object(ProductoEmpaquetado, "modificar_umbral", otro_usuario_primero):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, "50")

        assert "HX-Refresh" not in respuesta.headers
        assert respuesta.context["form"].non_field_errors() == [no_se_puede]
        assert no_se_puede.lower() in pagina(respuesta)
        paquete.refresh_from_db()
        assert (paquete.baja, paquete.umbral_minimo) == (True, 10)
        assert anuncios == []


# ############################################################################
# LOS NÚMEROS FUERA DE RANGO — D-699
# ############################################################################


@pytest.mark.django_db
class TestUmbralFueraDeRango:
    def test_el_umbral_fuera_de_rango(self, cliente, paquete, anuncios):
        """[CP-1306]"""
        assert "está seguro" in pagina(enviar(cliente, URL_GUARDAR, paquete, "2147483647"))

        for valor in ("2147483648", "9" * 31):
            respuesta = enviar(cliente, URL_GUARDAR, paquete, valor)
            assert errores(respuesta)["umbral_minimo"] == [
                "El umbral mínimo no puede superar 2.147.483.647."
            ], valor
            assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 10
        assert anuncios == []
