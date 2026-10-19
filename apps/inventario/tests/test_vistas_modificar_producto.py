"""
Pruebas de la pantalla de modificación de productos: empaquetado (CU-02) y
fraccionado (CU-05) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-02, CU-05, el DSS de CU-05, los contratos CO-03, CO-04, CO-07 y CO-08,
los DSD de CO-03 y CO-04, RF-01, RF-02, RF-06, RF-20, RF-21, RNF-10 y las decisiones
del autor D-58, D-59, D-61, D-62 y D-110 a D-114.

Del código existente se toman solo los nombres de las URL (editar_producto,
confirmar_edicion_producto, aplicar_edicion_producto) y el dato "form" que la
pantalla entrega a la plantilla (D-89). La URL de "Cancelar" es la acordada
(volver_edicion_producto, D-111). Los nombres de los campos son los del modelo.

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"      la confirmación de la modificación (D-111)
  "éxito"            la modificación se realizó (CU-02 y CU-05, paso 6)
  "no tiene acceso"  falta el permiso de modificar (D-110)
  "no existe"        el producto no existe o está dado de baja (DSD de CO-03)
  "no se pudo"       falla inesperada (D-112)
El nombre del producto aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos (DEP-08): para un usuario sin el permiso de modificar se quita ese
    permiso de la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import Categoria, Marca, Modelo, ProductoEmpaquetado, Tamano
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import PERMISOS_PROVISORIOS

URL_FORMULARIO = "inventario:editar_producto"
URL_GUARDAR = "inventario:confirmar_edicion_producto"  # "Guardar": pide la confirmación
URL_CANCELAR = "inventario:volver_edicion_producto"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "inventario:aplicar_edicion_producto"  # "Confirmar": guarda
URL_INVENTARIO = "inventario:inventario"

MODIFICABLES_EMPAQUETADO = {
    "nombre",
    "marca",
    "modelo",
    "categoria",
    "tamano",
    "cant_stock",
    "precio_compra",
    "cant_reposicion",
}
MODIFICABLES_FRACCIONADO = {"nombre", "cant_stock"}


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def url(nombre, producto):
    return reverse(nombre, args=[producto.pk])


def enviar(cliente, nombre, producto, datos):
    """Envía el formulario desde la pantalla (pedido de HTMX, sin recargar)."""
    return cliente.post(url(nombre, producto), datos, HTTP_HX_REQUEST="true")


def abrir(cliente, producto):
    return cliente.get(url(URL_FORMULARIO, producto), HTTP_HX_REQUEST="true")


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


def datos_empaquetado(paquete, **cambios):
    """Los datos modificables del empaquetado, como los envía el navegador."""
    datos = {
        "nombre": paquete.nombre,
        "marca": paquete.marca.pk,
        "modelo": paquete.modelo.pk,
        "categoria": paquete.categoria.pk,
        "tamano": paquete.tamano.pk,
        "cant_stock": str(int(paquete.cant_stock)),
        "precio_compra": str(paquete.precio_compra),
        "cant_reposicion": str(paquete.cant_reposicion),
    }
    datos.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return datos


def datos_fraccionado(fraccionado, **cambios):
    """Los datos modificables del fraccionado, como los envía el navegador."""
    datos = {"nombre": fraccionado.nombre, "cant_stock": str(fraccionado.cant_stock)}
    datos.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return datos


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de modificar productos (D-110)."""
    return Usuario.objects.create(email="empleado@gama.com", rol="empleado", is_active=True)


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-02 y CU-05)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_modificar():
    """El empleado conserva el permiso de ver el inventario, pero no el de modificar (DEP-08)."""
    with patch.dict(PERMISOS_PROVISORIOS, {"inventario.modificar_producto": set()}):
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
def stanley(db):
    """Otra marca activa, para cambiarle la marca al producto."""
    return Marca.objects.create(nombre="Stanley")


# ############################################################################
# 12. MODIFICACIÓN DE PRODUCTOS (PANTALLA) — CU-02, CU-05, CO-03, CO-04, CO-07,
#     CO-08, D-58, D-59, D-61, D-62, D-110 a D-114
# ############################################################################


class TestAccesoModificarProducto:
    @pytest.mark.parametrize(
        "nombre_url, metodo",
        [
            (URL_FORMULARIO, "get"),
            (URL_GUARDAR, "post"),
            (URL_CANCELAR, "post"),
            (URL_CONFIRMAR, "post"),
        ],
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, paquete, nombre_url, metodo):
        """[CP-198]"""
        respuesta = getattr(client, metodo)(url(nombre_url, paquete))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_modificar_segun_el_permiso(self, request, cliente, paquete, con_permiso):
        """[CP-200]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_modificar")

        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        assert (url(URL_FORMULARIO, paquete) in contenido) is con_permiso

    def test_sin_el_permiso_de_modificar(
        self, cliente, paquete, sin_permiso_de_modificar, anuncios
    ):
        """[CP-201]"""
        datos = datos_empaquetado(paquete, nombre="Otro nombre")

        respuestas = [
            abrir(cliente, paquete),
            enviar(cliente, URL_GUARDAR, paquete, datos),
            enviar(cliente, URL_CANCELAR, paquete, datos),
            enviar(cliente, URL_CONFIRMAR, paquete, datos),
        ]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert anuncios == []


class TestModificarProducto:
    def test_formulario_del_empaquetado_con_sus_datos_actuales(self, cliente, paquete, categoria):
        """[CP-202]"""
        Categoria.objects.create(nombre="Tornillos", padre=categoria)
        de_baja = [
            Categoria.objects.create(nombre="Viejas"),
            Marca.objects.create(nombre="Vieja"),
            Modelo.objects.create(nombre="Z900"),
            Tamano.objects.create(nombre="Gigante"),
        ]
        for objeto in de_baja:
            type(objeto).objects.filter(pk=objeto.pk).update(baja=True)

        form = abrir(cliente, paquete).context["form"]

        # Solo los datos modificables, completos con su información actual.
        assert set(form.fields) == MODIFICABLES_EMPAQUETADO
        assert form["nombre"].value() == "Caja de tornillos 6x40"
        assert str(form["marca"].value()) == str(paquete.marca.pk)
        assert str(form["categoria"].value()) == str(paquete.categoria.pk)
        assert Decimal(str(form["cant_stock"].value())) == 40
        assert Decimal(str(form["precio_compra"].value())) == Decimal("1000.00")
        assert Decimal(str(form["cant_reposicion"].value())) == 20
        # Las clasificaciones que se ofrecen son las activas.
        assert all(not opcion.baja for opcion in form.fields["categoria"].queryset)
        assert set(form.fields["marca"].queryset) == {paquete.marca}
        assert set(form.fields["modelo"].queryset) == {paquete.modelo}
        assert set(form.fields["tamano"].queryset) == {paquete.tamano}

    def test_formulario_del_fraccionado_con_sus_datos_actuales(self, cliente, fraccionado):
        """[CP-203]"""
        form = abrir(cliente, fraccionado).context["form"]

        assert set(form.fields) == MODIFICABLES_FRACCIONADO
        assert form["nombre"].value() == "Caja de clavos 2 pulgadas - a granel"
        assert Decimal(str(form["cant_stock"].value())) == 0

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja"])
    @pytest.mark.parametrize("nombre_url", [URL_FORMULARIO, URL_GUARDAR, URL_CONFIRMAR])
    def test_producto_inexistente_o_dado_de_baja(
        self, cliente, paquete, anuncios, caso, nombre_url
    ):
        """[CP-204]"""
        datos = datos_empaquetado(paquete, nombre="Otro nombre")
        if caso == "dado_de_baja":
            ProductoEmpaquetado.objects.filter(pk=paquete.pk).update(baja=True)
            destino = reverse(nombre_url, args=[paquete.pk])
        else:
            destino = reverse(nombre_url, args=[999999])

        if nombre_url == URL_FORMULARIO:
            respuesta = cliente.get(destino, HTTP_HX_REQUEST="true")
        else:
            respuesta = cliente.post(destino, datos, HTTP_HX_REQUEST="true")

        assert "no existe" in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert anuncios == []

    def test_guardar_pide_confirmacion_sin_modificar(self, cliente, paquete, anuncios):
        """[CP-205]"""
        datos = datos_empaquetado(paquete, nombre="Caja de tornillos 8x50")

        contenido = pagina(enviar(cliente, URL_GUARDAR, paquete, datos))

        assert "está seguro" in contenido
        assert "&quot;caja de tornillos 6x40&quot;" in contenido  # el producto que se modifica
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert anuncios == []

    def test_cancelar_vuelve_al_formulario_con_los_cambios(self, cliente, paquete, stanley):
        """[CP-206]"""
        datos = datos_empaquetado(
            paquete, nombre="Caja de tornillos 8x50", marca=stanley.pk, cant_stock="35"
        )

        respuesta = enviar(cliente, URL_CANCELAR, paquete, datos)

        form = respuesta.context["form"]
        assert form["nombre"].value() == "Caja de tornillos 8x50"
        assert str(form["marca"].value()) == str(stanley.pk)
        assert str(form["cant_stock"].value()) == "35"
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"

    def test_confirmar_modifica_el_empaquetado(self, cliente, usuario, paquete, stanley, anuncios):
        """[CP-207]"""
        datos = datos_empaquetado(
            paquete,
            nombre="Caja de tornillos 8x50",
            marca=stanley.pk,
            cant_stock="35",
            precio_compra="2000.00",
            cant_reposicion="30",
        )

        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, datos)

        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 8x50"
        assert paquete.marca == stanley
        assert paquete.cant_stock == 35 and paquete.cant_reposicion == 30
        assert str(paquete.precio_venta) == "4480.00"  # 2000 × 2,24
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de producto",
                "detalle": "Caja de tornillos 8x50",
                "exito": True,
                "error": None,
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        mensaje = "producto &quot;caja de tornillos 8x50&quot; modificado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')

    def test_modificar_un_empaquetado_actualiza_su_fraccionado(
        self, cliente, usuario, paquete_fraccionable, fraccionado, stanley, anuncios
    ):
        """[CP-208]"""
        datos = datos_empaquetado(paquete_fraccionable, marca=stanley.pk, precio_compra="2000.00")

        enviar(cliente, URL_CONFIRMAR, paquete_fraccionable, datos)

        fraccionado.refresh_from_db()
        assert fraccionado.marca == stanley
        assert str(fraccionado.precio_venta) == "44.80"  # 4480,00 / 100
        # Un solo anuncio: el del producto que modificó el usuario.
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de producto",
                "detalle": "Caja de clavos 2 pulgadas",
                "exito": True,
                "error": None,
            }
        ]

    def test_confirmar_modifica_el_fraccionado(self, cliente, usuario, fraccionado, anuncios):
        """[CP-209]"""
        datos = datos_fraccionado(fraccionado, nombre="Clavos sueltos", cant_stock="15")

        respuesta = enviar(cliente, URL_CONFIRMAR, fraccionado, datos)

        assert respuesta.headers.get("HX-Refresh") == "true"
        fraccionado.refresh_from_db()
        assert fraccionado.nombre == "Clavos sueltos"
        assert fraccionado.cant_stock == 15
        assert fraccionado.estado_stock == "Stock ideal"  # antes, "Sin stock"
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de producto",
                "detalle": "Clavos sueltos",
                "exito": True,
                "error": None,
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "producto &quot;clavos sueltos&quot; modificado con éxito" in contenido

    @pytest.mark.parametrize(
        "producto, stock, valido",
        [
            ("fraccionado", "2", True),
            ("fraccionado", "2.5", False),
            ("fraccionado_por_peso", "2.55", True),
            ("fraccionado_por_peso", "2.555", False),
        ],
    )
    def test_stock_del_fraccionado_segun_la_medicion(
        self, request, cliente, producto, stock, valido
    ):
        """[CP-210]"""
        fraccionado = request.getfixturevalue(producto)

        respuesta = enviar(
            cliente, URL_GUARDAR, fraccionado, datos_fraccionado(fraccionado, cant_stock=stock)
        )

        assert ("está seguro" in pagina(respuesta)) is valido
        if not valido:  # la confirmación no trae el formulario
            assert "cant_stock" in errores(respuesta)

    def test_precio_de_compra_cero_es_valido(self, cliente, paquete):
        """[CP-211]"""
        enviar(cliente, URL_CONFIRMAR, paquete, datos_empaquetado(paquete, precio_compra="0"))

        paquete.refresh_from_db()
        assert paquete.precio_compra == 0 and paquete.precio_venta == 0

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"nombre": None}, "nombre"),
            ({"marca": None}, "marca"),
            ({"cant_stock": None}, "cant_stock"),
            ({"cant_stock": "-1"}, "cant_stock"),
            ({"cant_stock": "2.5"}, "cant_stock"),
            ({"precio_compra": None}, "precio_compra"),
            ({"precio_compra": "-1"}, "precio_compra"),
            ({"precio_compra": "1000.555"}, "precio_compra"),
            ({"precio_compra": "5000000000"}, "precio_compra"),  # venta: 11.200.000.000
            ({"cant_reposicion": None}, "cant_reposicion"),
            ({"cant_reposicion": "0"}, "cant_reposicion"),
        ],
    )
    def test_un_dato_invalido_del_empaquetado_se_informa_en_su_campo(
        self, cliente, paquete, anuncios, cambios, campo
    ):
        """[CP-212]"""
        respuesta = enviar(cliente, URL_GUARDAR, paquete, datos_empaquetado(paquete, **cambios))

        assert campo in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40" and paquete.cant_stock == 40
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"nombre": None}, "nombre"),
            ({"cant_stock": None}, "cant_stock"),
            ({"cant_stock": "-1"}, "cant_stock"),
        ],
    )
    def test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo(
        self, cliente, fraccionado, anuncios, cambios, campo
    ):
        """[CP-213]"""
        respuesta = enviar(
            cliente, URL_GUARDAR, fraccionado, datos_fraccionado(fraccionado, **cambios)
        )

        assert campo in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        fraccionado.refresh_from_db()
        assert fraccionado.nombre == "Caja de clavos 2 pulgadas - a granel"
        assert anuncios == []

    @pytest.mark.parametrize(
        "producto, largo, valido",
        [
            ("paquete", 89, True),
            ("paquete", 90, False),
            ("fraccionado", 100, True),
            ("fraccionado", 101, False),
        ],
    )
    def test_largo_del_nombre(self, request, cliente, producto, largo, valido):
        """[CP-214]"""
        objeto = request.getfixturevalue(producto)
        armar = datos_empaquetado if producto == "paquete" else datos_fraccionado

        respuesta = enviar(cliente, URL_GUARDAR, objeto, armar(objeto, nombre="x" * largo))

        assert ("está seguro" in pagina(respuesta)) is valido
        if not valido:  # la confirmación no trae el formulario
            assert "nombre" in errores(respuesta)

    def test_al_confirmar_los_datos_ya_no_son_validos(self, cliente, paquete, stanley, anuncios):
        """[CP-215]"""
        datos = datos_empaquetado(paquete, marca=stanley.pk)
        enviar(cliente, URL_GUARDAR, paquete, datos)
        Marca.objects.filter(pk=stanley.pk).update(baja=True)  # otro usuario la da de baja

        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, datos)

        assert "HX-Refresh" not in respuesta.headers
        assert "marca" in errores(respuesta)
        paquete.refresh_from_db()
        assert paquete.marca != stanley
        assert anuncios == []

    def test_falla_inesperada_al_modificar(self, cliente, usuario, paquete, anuncios):
        """[CP-216]"""
        datos = datos_empaquetado(paquete, nombre="Caja de tornillos 8x50")

        with patch.object(
            ProductoEmpaquetado, "save", side_effect=DatabaseError("conexión perdida")
        ):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, datos)

        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Modificación de producto",
                "detalle": "Caja de tornillos 8x50",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-productos"')
