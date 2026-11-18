"""
Pruebas de la pantalla del alta manual del descuento por expiración (CU-119) —
Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-119, los contratos CO-134 y CO-135 y sus DSD, RNF-05, RNF-10, RF-20,
RF-21, el punto de contacto DEP-07b y las decisiones del autor D-149, D-153 a
D-155, D-164, D-220, D-224, D-228 a D-233, D-250, D-252 y D-253.

Creado el descuento de un producto con stock, se abre la carga automática de sus
lotes (D-252). Para seguir el pedido hasta el final, las pruebas cargan los lotes
en esa ventana, como lo haría el usuario.

Del código existente se toman solo el nombre de la URL de la pantalla de
descuentos y el dato "form" que la ventana entrega a la plantilla. Las URL de la
ventana (agregar_expiracion y aplicar_expiracion) y los nombres de los campos
(producto y los del modelo) son los acordados (D-233).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "creado con éxito"      el descuento se registró (CU-119 paso 6)
  "no se pudo crear"      falla inesperada al registrar
  "no tiene acceso"       falta el permiso de alta del descuento por expiración
  "no hay productos"      no hay productos a los que asociar un descuento (D-230)
  "cargados con éxito"    se cargaron los lotes del producto (CU-91 paso 6)

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso de alta (o sin el de cargar lotes)
    se quita ese permiso de la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from datetime import timedelta
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_VENTANA = "descuentos:agregar_expiracion"  # botón "Agregar desc." de la pestaña
URL_CONFIRMAR = "descuentos:aplicar_expiracion"  # "Confirmar": registra
URL_DESCUENTOS = "descuentos:descuentos"
URL_CARGAR_LOTES = "inventario:cargar_lotes"  # la carga automática de los lotes
URL_AGREGAR_LOTE = "inventario:agregar_lote"  # "+" de esa ventana
URL_CONFIRMAR_LOTES = "inventario:aplicar_lotes"  # "Confirmar" de esa ventana

CAMPOS = {"producto", "nombre_desc", "porcentaje_desc", "dias_anticipacion"}


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def ventana(cliente):
    """Abre la ventana del alta manual (pedido de HTMX)."""
    return cliente.get(reverse(URL_VENTANA), HTTP_HX_REQUEST="true")


def confirmar(cliente, datos):
    """Envía "Confirmar" (pedido de HTMX, sin recargar)."""
    return cliente.post(reverse(URL_CONFIRMAR), datos, HTTP_HX_REQUEST="true")


def formulario(elegido, **cambios):
    """Los datos del alta, como los envía el navegador: el producto elegido, por su id."""
    datos = {
        "producto": elegido.pk,
        "nombre_desc": "Vencimiento latex",
        "porcentaje_desc": "25",
        "dias_anticipacion": "10",
    }
    datos.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return datos


def opciones(respuesta):
    """Los productos que ofrece el desplegable, como los ve el usuario (sin la opción vacía)."""
    return [
        str(texto) for valor, texto in respuesta.context["form"].fields["producto"].choices if valor
    ]


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


def recarga(respuesta):
    """La respuesta recarga la pantalla de descuentos."""
    return respuesta.headers.get("HX-Refresh") == "true"


def lleva_a_los_lotes(respuesta, producto):
    """La respuesta lleva a la carga automática de los lotes del producto."""
    return respuesta.status_code == 302 and respuesta.url == reverse(
        URL_CARGAR_LOTES, args=[producto.pk]
    )


def cargar_lotes(cliente, producto):
    """
    En la carga automática del producto, carga todas sus unidades en un lote que
    vence en 30 días y confirma, como lo haría el usuario. Devuelve la respuesta
    de "Confirmar".
    """
    cliente.get(reverse(URL_CARGAR_LOTES, args=[producto.pk]), HTTP_HX_REQUEST="true")
    vence = (timezone.localdate() + timedelta(days=30)).isoformat()
    cliente.post(
        reverse(URL_AGREGAR_LOTE, args=[producto.pk]),
        {"cantidad": str(producto.cant_stock.normalize()), "fecha": vence},
        HTTP_HX_REQUEST="true",
    )
    return cliente.post(reverse(URL_CONFIRMAR_LOTES, args=[producto.pk]), HTTP_HX_REQUEST="true")


def pestana_expiracion(cliente):
    """La pestaña de los descuentos por expiración, donde aparecen los mensajes al recargarse."""
    return pagina(cliente.get(reverse(URL_DESCUENTOS), {"pestana": "expiracion"}))


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver los descuentos y de alta por expiración."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-119)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_alta(usuario):
    """El empleado conserva el permiso de ver los descuentos, pero no el de alta por expiración."""
    usuario.roles.set([rol_sin_permiso("descuentos.alta_descuento_expiracion")])


@pytest.fixture
def sin_permiso_de_lotes(usuario):
    """El empleado pierde el permiso de cargar lotes."""
    usuario.roles.set([rol_sin_permiso("inventario.cargar_lotes")])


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
def variedad(datos_paquete, paquete_expirable, paquete_expirable_por_peso, otro_paquete):
    """
    Productos de todos los casos (D-228):
      admitidos:    CEM001 y CEM001F (expirables, sin descuento) y ACE001 (su
                    descuento por expiración está dado de baja);
      no admitidos: LAT004 (ya tiene un descuento por expiración), TOR002 (no es
                    expirable) y YES001 (expirable, dado de baja).
    """
    DescPorExpiracion.crear("Vencimiento anterior", 10, 5, paquete_expirable)
    aceite = ProductoEmpaquetado.crear(
        **dict(datos_paquete, nombre="Aceite de lino 1 L", cod_producto="ACE001", es_expirable=True)
    )
    DescPorExpiracion.crear("Vto aceite", 15, 5, aceite).dar_baja()
    yeso = ProductoEmpaquetado.crear(
        **dict(datos_paquete, nombre="Bolsa de yeso 5 kg", cod_producto="YES001", es_expirable=True)
    )
    ProductoEmpaquetado.objects.filter(pk=yeso.pk).update(baja=True)
    return {
        "aceite": aceite,
        "cemento": paquete_expirable_por_peso,
        "latex": paquete_expirable,
        "tornillos": otro_paquete,
        "yeso": yeso,
    }


# ############################################################################
# 15. ALTA MANUAL DEL DESCUENTO POR EXPIRACIÓN — CU-119, CO-134, CO-135, D-228 a D-233
# ############################################################################


class TestAccesoAltaManualExpiracion:
    @pytest.mark.parametrize("url, metodo", [(URL_VENTANA, "get"), (URL_CONFIRMAR, "post")])
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db, url, metodo):
        """[CP-436]"""
        respuesta = getattr(client, metodo)(reverse(url))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_alta_segun_el_permiso(self, request, cliente, con_permiso):
        """[CP-437]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_alta")

        contenido = pestana_expiracion(cliente)

        assert (reverse(URL_VENTANA) in contenido) is con_permiso

    def test_sin_el_permiso_de_alta(
        self, cliente, paquete_expirable, sin_permiso_de_alta, anuncios
    ):
        """[CP-438]"""
        respuestas = [ventana(cliente), confirmar(cliente, formulario(paquete_expirable))]

        for respuesta in respuestas:
            contenido = pagina(respuesta)
            assert "no tiene acceso" in contenido
            assert "latex interior 4 l" not in contenido
        assert not DescPorExpiracion.objects.exists()
        assert anuncios == []


class TestAltaManualExpiracion:
    def test_la_ventana_ofrece_solo_los_productos_admitidos(self, cliente, variedad):
        """[CP-439]"""
        respuesta = ventana(cliente)

        # Empaquetados y fraccionados, ordenados por nombre, con su código.
        assert opciones(respuesta) == [
            "Aceite de lino 1 L (ACE001)",
            "Bolsa de cemento 25 kg (CEM001)",
            "Bolsa de cemento 25 kg - a granel (CEM001F)",
        ]
        form = respuesta.context["form"]
        assert set(form.fields) == CAMPOS
        assert all(form[campo].value() in (None, "") for campo in CAMPOS)  # todo vacío
        assert reverse(URL_CONFIRMAR) in pagina(respuesta)

    def test_sin_productos_admitidos(self, cliente, paquete_expirable, otro_paquete):
        """[CP-440]"""
        DescPorExpiracion.crear("Vencimiento latex", 25, 10, paquete_expirable)

        contenido = pagina(ventana(cliente))

        assert "no hay productos expirables sin descuento por expiración" in contenido
        assert reverse(URL_CONFIRMAR) not in contenido  # sin formulario

    def test_confirmar_registra_el_descuento(self, cliente, usuario, paquete_expirable, anuncios):
        """[CP-441]"""
        respuesta = confirmar(cliente, formulario(paquete_expirable))

        descuento = DescPorExpiracion.objects.get(producto=paquete_expirable)
        assert descuento.nombre_desc == "Vencimiento latex"
        assert descuento.porcentaje_desc == 25
        assert descuento.dias_anticipacion == 10
        assert descuento.estado_desc == "Inactivo"  # sin lotes (D-155)
        assert not descuento.producto.lotes.exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de descuento por expiración",
                "detalle": "Vencimiento latex",
                "exito": True,
                "error": None,
            }
        ]
        # LAT004 tiene stock: sigue la carga de sus lotes (D-252).
        assert lleva_a_los_lotes(respuesta, paquete_expirable)
        contenido = pestana_expiracion(cliente)
        mensaje = "descuento por expiración &quot;vencimiento latex&quot; creado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-descuentos"')

    def test_un_producto_con_su_descuento_dado_de_baja_admite_otro(
        self, cliente, paquete_expirable
    ):
        """[CP-442]"""
        DescPorExpiracion.crear("Vencimiento anterior", 10, 5, paquete_expirable).dar_baja()

        assert opciones(ventana(cliente)) == ["Latex interior 4 L (LAT004)"]
        respuesta = confirmar(cliente, formulario(paquete_expirable))

        assert lleva_a_los_lotes(respuesta, paquete_expirable)  # tiene stock
        vigentes = DescPorExpiracion.objects.filter(producto=paquete_expirable, baja=False)
        assert [d.nombre_desc for d in vigentes] == ["Vencimiento latex"]

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"producto": None}, "producto"),
            ({"nombre_desc": None}, "nombre_desc"),
            ({"porcentaje_desc": None}, "porcentaje_desc"),
            ({"dias_anticipacion": None}, "dias_anticipacion"),
            ({"nombre_desc": "V" * 51}, "nombre_desc"),
            ({"porcentaje_desc": "0"}, "porcentaje_desc"),
            ({"porcentaje_desc": "100"}, "porcentaje_desc"),
            ({"porcentaje_desc": "12.5"}, "porcentaje_desc"),
            ({"porcentaje_desc": "abc"}, "porcentaje_desc"),
            ({"dias_anticipacion": "1"}, "dias_anticipacion"),
            ({"dias_anticipacion": "2.5"}, "dias_anticipacion"),
            ({"dias_anticipacion": "abc"}, "dias_anticipacion"),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, paquete_expirable, anuncios, cambios, campo
    ):
        """[CP-443]"""
        respuesta = confirmar(cliente, formulario(paquete_expirable, **cambios))

        assert set(errores(respuesta)) == {campo}
        if campo == "producto":
            assert "debe seleccionar un producto" in pagina(respuesta)
        assert not recarga(respuesta)  # la ventana sigue abierta, con el error
        assert not DescPorExpiracion.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios",
        [
            {"porcentaje_desc": "1"},
            {"porcentaje_desc": "99"},
            {"dias_anticipacion": "2"},
            {"nombre_desc": "V" * 50},
        ],
    )
    def test_valores_limite_validos(self, cliente, paquete_expirable, cambios):
        """[CP-444]"""
        respuesta = confirmar(cliente, formulario(paquete_expirable, **cambios))

        assert DescPorExpiracion.objects.filter(producto=paquete_expirable).exists()
        assert lleva_a_los_lotes(respuesta, paquete_expirable)  # tiene stock

    @pytest.mark.parametrize(
        "caso", ["inexistente", "con_descuento", "no_expirable", "dado_de_baja"]
    )
    def test_al_confirmar_el_producto_ya_no_se_admite(self, cliente, variedad, anuncios, caso):
        """[CP-445]"""
        producto = {
            "inexistente": ProductoEmpaquetado(pk=999999),
            "con_descuento": variedad["latex"],
            "no_expirable": variedad["tornillos"],
            "dado_de_baja": variedad["yeso"],
        }[caso]
        antes = DescPorExpiracion.objects.count()

        respuesta = confirmar(cliente, formulario(producto, nombre_desc="Nuevo vencimiento"))

        assert set(errores(respuesta)) == {"producto"}
        assert not recarga(respuesta)
        assert DescPorExpiracion.objects.count() == antes
        assert anuncios == []

    def test_falla_inesperada_al_registrar(self, cliente, usuario, paquete_expirable, anuncios):
        """[CP-446]"""
        with patch.object(DescPorExpiracion, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = confirmar(cliente, formulario(paquete_expirable))

        assert not DescPorExpiracion.objects.exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de descuento por expiración",
                "detalle": "Vencimiento latex",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert recarga(respuesta)
        contenido = pestana_expiracion(cliente)
        assert "no se pudo crear el descuento por expiración" in contenido
        assert contenido.index("no se pudo crear") < contenido.index('id="tabla-descuentos"')

    @pytest.mark.parametrize("fraccionable", [False, True], ids=["empaquetado", "fraccionable"])
    def test_con_stock_se_abre_la_carga_de_lotes(
        self, cliente, paquete_expirable, paquete_expirable_por_peso, fraccionable
    ):
        """[CP-447]"""
        producto = paquete_expirable_por_peso if fraccionable else paquete_expirable

        respuesta = confirmar(cliente, formulario(producto))

        # El producto tiene stock (LAT004, 30 unidades; CEM001, 12 bolsas): creado su
        # descuento, la respuesta lleva a la carga automática de sus lotes.
        assert lleva_a_los_lotes(respuesta, producto)
        ventana_lotes = cliente.get(respuesta.url, HTTP_HX_REQUEST="true")
        restantes = f"cargue las {producto.cant_stock.normalize():f} unidades restantes"
        assert restantes in pagina(ventana_lotes)

        # Cargados los lotes, recarga la pantalla de descuentos: el alta manual no
        # sigue con el fraccionado (D-231, D-252).
        assert recarga(cargar_lotes(cliente, producto))
        contenido = pestana_expiracion(cliente)
        assert "&quot;vencimiento latex&quot; creado con éxito" in contenido
        assert "cargados con éxito" in contenido

    def test_sin_el_permiso_de_cargar_lotes_recarga(
        self, cliente, paquete_expirable, sin_permiso_de_lotes
    ):
        """[CP-482]"""
        respuesta = confirmar(cliente, formulario(paquete_expirable))

        # Sin el permiso no se abre la carga: las unidades quedan por cargar (D-253).
        assert DescPorExpiracion.objects.filter(producto=paquete_expirable).exists()
        assert recarga(respuesta)


# ############################################################################
# LOS DÍAS DE ANTICIPACIÓN FUERA DE RANGO — D-702
# ############################################################################


@pytest.mark.django_db
class TestDiasFueraDeRangoAltaManual:
    def test_los_dias_fuera_de_rango(self, cliente, paquete_expirable, anuncios):
        """[CP-1310] Paso 1."""
        for valor in ("4381", "9" * 31):
            respuesta = confirmar(cliente, formulario(paquete_expirable, dias_anticipacion=valor))
            assert errores(respuesta)["dias_anticipacion"] == [
                "Los días de anticipación no pueden superar 4.380."
            ], valor
        assert not DescPorExpiracion.objects.exists()
        assert anuncios == []


# ############################################################################
# 25. CAJA BLANCA DEL ALTA MANUAL POR EXPIRACIÓN — D-914
# ############################################################################


class TestCajaBlancaAltaManual:
    def test_al_registrar_otro_le_creo_un_descuento(self, cliente, paquete_expirable, anuncios):
        """[CP-1644]"""
        crear = DescPorExpiracion.crear

        def con_un_alta_en_el_medio(*args, **kwargs):
            # Entre la validación del formulario y el registro, otro usuario le crea uno.
            crear("Creado mientras tanto", 10, 5, kwargs["producto"])
            return crear(*args, **kwargs)

        with patch.object(DescPorExpiracion, "crear", side_effect=con_un_alta_en_el_medio):
            respuesta = confirmar(cliente, formulario(paquete_expirable))

        assert set(errores(respuesta)) == {"producto"}
        assert not recarga(respuesta)
        nombres = list(DescPorExpiracion.objects.values_list("nombre_desc", flat=True))
        assert nombres == ["Creado mientras tanto"]
        assert anuncios == []
