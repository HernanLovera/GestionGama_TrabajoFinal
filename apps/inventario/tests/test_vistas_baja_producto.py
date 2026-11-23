"""
Pruebas de la pantalla de baja de productos (CU-03 y CU-06) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base (la baja lógica del paquete y de su
fraccionado), lo que se anuncia para las notificaciones y lo que se les pregunta o
avisa a los demás módulos.

Fuentes: CU-03, CU-06, los contratos CO-05 y CO-06, el DSS de CU-03, los DSD de
CO-05 y CO-06, RF-01, RF-20, RNF-10 y las decisiones del autor D-44, D-48 a D-51 y
D-139 a D-146.

Del código existente se toman solo los nombres de las URL: eliminar_producto (pedir
la baja, CO-05) y aplicar_eliminar (confirmarla, CO-06).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"                        la confirmación (CU-03 paso 2)
  "stock restante"                     el stock del paquete, en la confirmación
  "pedido pendiente", "consulta de disponibilidad pendiente", "reserva pendiente"
                                       lo que impide la baja (DSD de CO-05)
  "éxito"                              la baja se realizó (CU-03 paso 6)
  "no tiene acceso"                    falta el permiso de dar de baja productos
  "no existe"                          el producto no existe o ya está dado de baja
  "sin su empaquetado de origen"       se pidió la baja de un fraccionado (D-142)
  "no se pudo"                         falla inesperada
El nombre del producto aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras), donde los usa cada pieza:
  - permisos (DEP-08): para un usuario sin el permiso de dar de baja se quita ese
    permiso de la respuesta provisoria de permisos;
  - reservas (DEP-03): en la pantalla, que las consulta al pedir la baja (DSD de
    CO-05), y en el modelo, que las vuelve a consultar al confirmarla (CU-03 paso
    4); pedidos y consultas (DEP-01, DEP-02) son los reales (D-1043);
  - descuentos: los que dejan de aplicarse (DEP-10, nuevo, D-141), en la pantalla,
    y quitar_de_descuentos (DEP-04), en el modelo;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada.
"""

import re
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_PEDIR = "inventario:eliminar_producto"  # el tacho: pide la baja (CO-05)
URL_CONFIRMAR = "inventario:aplicar_eliminar"  # "Confirmar" (CO-06)
URL_INVENTARIO = "inventario:inventario"

PANTALLA = "apps.inventario.views.productos"
MODELO = "apps.inventario.models"
# Las reservas se simulan; pedidos y consultas son los reales (D-1043).
PENDIENTES = {
    "reserva": "producto_en_reserva_pendiente",  # DEP-03
}
NOMBRE = "Caja de clavos 2 pulgadas"


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def url(nombre, producto):
    return reverse(nombre, args=[producto.pk])


def pedir_baja(cliente, producto):
    return cliente.get(url(URL_PEDIR, producto), HTTP_HX_REQUEST="true")


def confirmar_baja(cliente, producto):
    return cliente.post(url(URL_CONFIRMAR, producto), HTTP_HX_REQUEST="true")


def dado_de_baja(producto):
    producto.refresh_from_db()
    return producto.baja


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de dar de baja productos (D-140)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-03)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_baja(usuario):
    """El empleado conserva el permiso de ver el inventario, pero no el de dar de baja."""
    usuario.roles.set([rol_sin_permiso("inventario.baja_producto")])


@pytest.fixture
def modulos():
    """
    Los demás módulos, simulados donde los usa cada pieza. Por defecto el producto no
    participa de nada pendiente y no tiene descuentos.
    """
    simulados = {}
    parches = []
    for clave, funcion in PENDIENTES.items():
        for lugar in (PANTALLA, MODELO):
            parche = patch(f"{lugar}.{funcion}", return_value=False)
            simulados[f"{clave}_{'pantalla' if lugar == PANTALLA else 'modelo'}"] = parche.start()
            parches.append(parche)
    for nombre, destino, valor in (
        ("descuentos", f"{PANTALLA}.descuentos_del_producto", []),  # DEP-10
        ("quitar", f"{MODELO}.quitar_de_descuentos", None),  # DEP-04
    ):
        parche = patch(destino, return_value=valor)
        simulados[nombre] = parche.start()
        parches.append(parche)
    yield SimpleNamespace(**simulados)
    for parche in parches:
        parche.stop()


def pendiente_real(clave, producto):
    """Un pedido o una consulta de disponibilidad pendientes reales, con el producto."""
    from django.utils import timezone

    from apps.pedidos.models import ItemPedido, Pedido
    from apps.proveedores.models import Consulta, Proveedor

    gerente = crear_usuario(roles=Rol.objects.filter(pk=1))
    perez = Proveedor.crear("Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "", "")
    if clave == "pedido":
        pedido = Pedido.objects.create(
            cod_pedido="PED-00000001",
            usuario=gerente,
            proveedor=perez,
            estado_pedido="Pendiente",
            fecha_hora_creacion=timezone.now(),
        )
        ItemPedido.objects.create(
            pedido=pedido, producto=producto, cantidad=20, precio_total_compra=Decimal("20000.00")
        )
    else:
        Consulta.consultar(gerente, [perez], [(producto, 20)], "Necesitamos reponer stock.")


def pendiente(modulos, clave, condicion=lambda producto: True):
    """El producto participa de un pendiente (pedido, consulta o reserva), en los dos lugares."""
    for lugar in ("pantalla", "modelo"):
        getattr(modulos, f"{clave}_{lugar}").side_effect = condicion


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
# 18. BAJA DE PRODUCTOS (PANTALLA) — CU-03, CU-06, CO-05, CO-06, D-44, D-48 a
#     D-51, D-139 a D-146
# ############################################################################


class TestAccesoBaja:
    @pytest.mark.parametrize("nombre_url, metodo", [(URL_PEDIR, "get"), (URL_CONFIRMAR, "post")])
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, paquete, nombre_url, metodo):
        """[CP-269]"""
        respuesta = getattr(client, metodo)(url(nombre_url, paquete))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_baja_segun_el_permiso(self, request, cliente, paquete, con_permiso):
        """[CP-271]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_baja")

        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        assert (url(URL_PEDIR, paquete) in contenido) is con_permiso

    def test_sin_el_permiso_de_baja(self, cliente, paquete, sin_permiso_de_baja, modulos, anuncios):
        """[CP-272]"""
        for respuesta in (pedir_baja(cliente, paquete), confirmar_baja(cliente, paquete)):
            assert "no tiene acceso" in pagina(respuesta)
        assert dado_de_baja(paquete) is False
        assert anuncios == []


class TestBajaProducto:
    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja"])
    @pytest.mark.parametrize("nombre_url, metodo", [(URL_PEDIR, "get"), (URL_CONFIRMAR, "post")])
    def test_producto_inexistente_o_dado_de_baja(
        self, cliente, paquete, modulos, anuncios, caso, nombre_url, metodo
    ):
        """[CP-273]"""
        if caso == "inexistente":
            pk = 999999
        else:
            ProductoEmpaquetado.objects.filter(pk=paquete.pk).update(baja=True)
            pk = paquete.pk

        respuesta = getattr(cliente, metodo)(reverse(nombre_url, args=[pk]), HTTP_HX_REQUEST="true")

        assert "el producto no existe" in pagina(respuesta)
        assert anuncios == []

    @pytest.mark.parametrize("nombre_url, metodo", [(URL_PEDIR, "get"), (URL_CONFIRMAR, "post")])
    def test_un_fraccionado_no_se_da_de_baja_sin_su_paquete(
        self, cliente, fraccionado, modulos, anuncios, nombre_url, metodo
    ):
        """[CP-274]"""
        respuesta = getattr(cliente, metodo)(url(nombre_url, fraccionado), HTTP_HX_REQUEST="true")

        assert (
            "no se puede dar de baja un producto fraccionado sin su empaquetado de origen"
            in pagina(respuesta)
        )
        assert dado_de_baja(fraccionado) is False
        assert dado_de_baja(fraccionado.producto_origen) is False
        assert anuncios == []

    def test_pedir_la_baja_muestra_la_confirmacion(self, cliente, fraccionado, modulos, anuncios):
        """[CP-275]"""
        paquete = fraccionado.producto_origen
        modulos.descuentos.return_value = ["Descuento de verano", "Liquidación de clavos"]

        contenido = pagina(pedir_baja(cliente, paquete))

        assert f"está seguro de que quiere dar de baja &quot;{NOMBRE.lower()}&quot;" in contenido
        assert "stock restante: 40 paquetes" in contenido
        assert "descuento de verano" in contenido
        assert "liquidación de clavos" in contenido
        assert (
            "también se dará de baja su producto fraccionado "
            f"&quot;{NOMBRE.lower()} - a granel&quot;" in contenido
        )
        assert url(URL_CONFIRMAR, paquete) in contenido  # el botón "Confirmar"
        assert modulos.descuentos.call_args.args[0].pk == paquete.pk
        assert dado_de_baja(paquete) is False
        assert anuncios == []

    def test_confirmacion_sin_fraccionado_ni_descuentos(self, cliente, paquete, modulos):
        """[CP-276]"""
        contenido = pagina(pedir_baja(cliente, paquete))

        assert "está seguro" in contenido
        assert "stock restante: 40 paquetes" in contenido
        assert "producto fraccionado" not in contenido
        assert "descuento" not in contenido

    @pytest.mark.parametrize(
        "clave, de_quien, frase",
        [
            ("pedido", "paquete", "pedido pendiente"),
            ("consulta", "paquete", "consulta de disponibilidad pendiente"),
            ("reserva", "paquete", "reserva pendiente"),
            ("reserva", "fraccionado", "reserva pendiente"),
        ],
    )
    def test_lo_que_impide_la_baja_se_informa_al_pedirla(
        self, cliente, fraccionado, modulos, anuncios, clave, de_quien, frase
    ):
        """[CP-277]"""
        paquete = fraccionado.producto_origen
        afectado = paquete if de_quien == "paquete" else fraccionado
        if clave == "reserva":
            pendiente(modulos, clave, lambda producto: producto.pk == afectado.pk)
        else:
            pendiente_real(clave, afectado)

        contenido = pagina(pedir_baja(cliente, paquete))

        assert frase in contenido
        assert "está seguro" not in contenido
        assert url(URL_CONFIRMAR, paquete) not in contenido  # sin "Confirmar"
        assert dado_de_baja(paquete) is False
        assert anuncios == []

    @pytest.mark.parametrize(
        "con_fraccionado, detalle, mensaje",
        [
            (
                False,
                "Caja de tornillos 6x40",
                "producto &quot;caja de tornillos 6x40&quot; dado de baja con éxito",
            ),
            (
                True,
                f"{NOMBRE} y {NOMBRE} - a granel",
                f"productos &quot;{NOMBRE.lower()}&quot; y &quot;{NOMBRE.lower()} - a granel&quot; "
                "dados de baja con éxito",
            ),
        ],
    )
    def test_confirmar_da_de_baja(
        self, request, cliente, usuario, modulos, anuncios, con_fraccionado, detalle, mensaje
    ):
        """[CP-278]"""
        if con_fraccionado:
            fraccionado = request.getfixturevalue("fraccionado")
            paquete = fraccionado.producto_origen
        else:
            paquete = request.getfixturevalue("paquete")

        respuesta = confirmar_baja(cliente, paquete)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert dado_de_baja(paquete) is True
        if con_fraccionado:
            assert dado_de_baja(fraccionado) is True
        assert any(c.args[0].pk == paquete.pk for c in modulos.quitar.call_args_list)
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Baja de producto",
                "detalle": detalle,
                "exito": True,
                "error": None,
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')

    def test_lo_que_impide_la_baja_se_informa_al_confirmarla(
        self, cliente, paquete, modulos, anuncios
    ):
        """[CP-279]"""
        # El pedido pendiente aparece después de pedir la baja: lo detecta el modelo.
        pendiente_real("pedido", paquete)

        respuesta = confirmar_baja(cliente, paquete)

        assert "HX-Refresh" not in respuesta.headers
        assert "pedido pendiente" in pagina(respuesta)
        assert dado_de_baja(paquete) is False
        assert anuncios == []

    def test_falla_inesperada_al_dar_de_baja(
        self, cliente, usuario, fraccionado, modulos, anuncios
    ):
        """[CP-280]"""
        paquete = fraccionado.producto_origen
        modulos.quitar.side_effect = RuntimeError("descuentos no responde")

        respuesta = confirmar_baja(cliente, paquete)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert dado_de_baja(paquete) is False
        assert dado_de_baja(fraccionado) is False
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Baja de producto",
                "detalle": f"{NOMBRE} y {NOMBRE} - a granel",
                "exito": False,
                "error": "descuentos no responde",
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-productos"')


# ############################################################################
# 19. INTEGRACIÓN CON PEDIDOS, PROVEEDORES, RESERVAS Y DESCUENTOS — D-52
# ############################################################################


class TestIntegracionBajaProducto:
    def test_baja_con_los_modulos_reales(self, cliente, fraccionado):
        """[CP-281]"""
        from apps.descuentos.models import DescPorPlazo

        # Precondición: el paquete y su fraccionado tienen un descuento por plazo
        # activo y no participan de pedidos, consultas ni reservas pendientes. Sin
        # simuladores: la baja consulta a los módulos reales.
        paquete = fraccionado.producto_origen
        liquidacion = DescPorPlazo.crear(
            [paquete, fraccionado], "Liquidación de invierno", 15, 1, 1, 31, 12
        )

        # Paso 1: la confirmación nombra el descuento que dejará de aplicarse.
        confirmacion = pagina(pedir_baja(cliente, paquete))
        assert "dejarán de aplicarse los descuentos: liquidación de invierno." in confirmacion

        # Paso 2: el paquete y su fraccionado quedan dados de baja (CU-03, CU-06).
        confirmar_baja(cliente, paquete)
        assert dado_de_baja(paquete)
        assert dado_de_baja(fraccionado)

        # Y siguen en el descuento, tachados y con la aclaración (CU-93).
        ventana = cliente.get(
            reverse("descuentos:ver_productos_plazo", args=[liquidacion.pk]),
            HTTP_HX_REQUEST="true",
        ).content.decode()
        for producto in (paquete, fraccionado):
            fila = re.search(
                rf"<tr\b[^>]*>(?:(?!</tr>).)*{producto.cod_producto}(?:(?!</tr>).)*</tr>",
                ventana,
                re.S,
            )
            assert fila is not None, producto.cod_producto
            assert 'class="tachado"' in fila.group(0)
            assert "dado de baja" in fila.group(0)
