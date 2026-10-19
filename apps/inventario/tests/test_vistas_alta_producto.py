"""
Pruebas de la pantalla de alta de producto empaquetado (CU-01) y del alta automática
de su fraccionado (CU-04) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-01, CU-04, el DSS de CU-01, los contratos CO-01 y CO-02, sus DSD,
RF-01, RF-02, RF-06, RF-20, RF-21, RNF-10 y las decisiones del autor D-58, D-104
y D-105 a D-109.

Del código existente se toman solo los nombres de las URL (agregar_producto,
confirmar_agregar, volver_agregar, aplicar_agregar) y el dato "form" que la
pantalla entrega a la plantilla (D-89). Los nombres de los campos son los del
modelo; el código del fraccionado se llama cod_fraccionable, como en CO-02.

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"      la confirmación del alta (D-106)
  "éxito"            el alta se realizó (CU-01 paso 8)
  "no tiene acceso"  falta el permiso de alta (D-105)
  "no se pudo"       falla inesperada (D-107)
El nombre del producto aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos (DEP-08): para un usuario sin el permiso de alta se quita ese permiso
    de la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import (
    Categoria,
    Marca,
    Modelo,
    Producto,
    ProductoEmpaquetado,
    ProductoFraccionado,
    Tamano,
)
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import PERMISOS_PROVISORIOS

URL_FORMULARIO = "inventario:agregar_producto"
URL_AGREGAR = "inventario:confirmar_agregar"  # "Agregar": pide la confirmación
URL_CANCELAR = "inventario:volver_agregar"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "inventario:aplicar_agregar"  # "Confirmar": registra
URL_INVENTARIO = "inventario:inventario"


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def enviar(cliente, url, datos):
    """Envía el formulario desde la pantalla (pedido de HTMX, sin recargar)."""
    return cliente.post(reverse(url), datos, HTTP_HX_REQUEST="true")


def formulario(datos_paquete, **cambios):
    """
    Datos del formulario de alta, como los envía el navegador: las clasificaciones
    por su id, los números como texto, un dato vacío como "" y las casillas
    marcadas como "on" (las desmarcadas no se envían).
    """
    enviados = {}
    for campo, valor in dict(datos_paquete, **cambios).items():
        if isinstance(valor, bool):
            if valor:
                enviados[campo] = "on"
        elif valor is None:
            enviados[campo] = ""
        elif hasattr(valor, "pk"):
            enviados[campo] = valor.pk
        else:
            enviados[campo] = str(valor)
    return enviados


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de alta (D-105)."""
    return Usuario.objects.create(email="empleado@gama.com", rol="empleado", is_active=True)


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-01)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_alta():
    """El empleado conserva el permiso de ver el inventario, pero no el de alta (DEP-08)."""
    with patch.dict(PERMISOS_PROVISORIOS, {"inventario.alta_producto": set()}):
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
# 11. ALTA DE PRODUCTO EMPAQUETADO (PANTALLA) — CU-01, CU-04, CO-01, CO-02,
#     D-58, D-104 a D-109
# ############################################################################


class TestAccesoAltaProducto:
    @pytest.mark.parametrize(
        "url, metodo",
        [
            (URL_FORMULARIO, "get"),
            (URL_AGREGAR, "post"),
            (URL_CANCELAR, "post"),
            (URL_CONFIRMAR, "post"),
        ],
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db, url, metodo):
        """[CP-181]"""
        respuesta = getattr(client, metodo)(reverse(url))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_alta_segun_el_permiso(self, request, cliente, formula, con_permiso):
        """[CP-183]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_alta")

        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        assert (reverse(URL_FORMULARIO) in contenido) is con_permiso

    def test_sin_el_permiso_de_alta(self, cliente, datos_paquete, sin_permiso_de_alta, anuncios):
        """[CP-184]"""
        datos = formulario(datos_paquete)

        respuestas = [
            cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true"),
            enviar(cliente, URL_AGREGAR, datos),
            enviar(cliente, URL_CANCELAR, datos),
            enviar(cliente, URL_CONFIRMAR, datos),
        ]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []


class TestAltaProducto:
    def test_el_formulario_ofrece_las_clasificaciones_activas(
        self, cliente, categoria, marca, modelo, tamano
    ):
        """[CP-185]"""
        subcategoria = Categoria.objects.create(nombre="Tornillos", padre=categoria)
        de_baja = [
            Categoria.objects.create(nombre="Viejas"),
            Marca.objects.create(nombre="Vieja"),
            Modelo.objects.create(nombre="Z900"),
            Tamano.objects.create(nombre="Gigante"),
        ]
        for objeto in de_baja:
            type(objeto).objects.filter(pk=objeto.pk).update(baja=True)

        campos = cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true").context["form"].fields

        assert set(campos["categoria"].queryset) == {categoria, subcategoria}
        assert set(campos["marca"].queryset) == {marca}
        assert set(campos["modelo"].queryset) == {modelo}
        assert set(campos["tamano"].queryset) == {tamano}
        assert {valor for valor, _ in campos["tipo_medicion"].choices if valor} == {
            "Unidades",
            "Peso",
        }
        assert "cod_fraccionable" in campos

    def test_agregar_pide_confirmacion_sin_registrar(self, cliente, datos_paquete, anuncios):
        """[CP-186]"""
        contenido = pagina(enviar(cliente, URL_AGREGAR, formulario(datos_paquete)))

        assert "está seguro" in contenido
        assert "&quot;caja de tornillos 6x40&quot;" in contenido
        assert not Producto.objects.exists()
        assert anuncios == []

    def test_cancelar_vuelve_al_formulario_con_los_datos(self, cliente, datos_paquete, anuncios):
        """[CP-187]"""
        datos = formulario(datos_paquete, es_fraccionable=True, cod_fraccionable="TOR001F")

        respuesta = enviar(cliente, URL_CANCELAR, datos)

        form = respuesta.context["form"]
        assert form["nombre"].value() == "Caja de tornillos 6x40"
        assert form["cod_producto"].value() == "TOR001"
        assert str(form["marca"].value()) == str(datos_paquete["marca"].pk)
        assert form["cod_fraccionable"].value() == "TOR001F"
        assert "está seguro" not in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []

    def test_confirmar_registra_el_producto(self, cliente, usuario, datos_paquete, anuncios):
        """[CP-188]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete))

        # La pantalla del inventario se recarga (con los filtros que tenía).
        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert paquete.marca == datos_paquete["marca"]
        assert str(paquete.precio_venta) == "2240.00"  # 1000 × 2,24
        assert not ProductoFraccionado.objects.exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de producto",
                "detalle": "Caja de tornillos 6x40",
                "exito": True,
                "error": None,
            }
        ]
        # Al recargarse, el mensaje aparece arriba de la lista de productos.
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        mensaje = "producto &quot;caja de tornillos 6x40&quot; registrado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')

    def test_confirmar_un_fraccionable_registra_los_dos_productos(
        self, cliente, usuario, datos_paquete, anuncios
    ):
        """[CP-189]"""
        datos = formulario(datos_paquete, es_fraccionable=True, cod_fraccionable="TOR001F")

        enviar(cliente, URL_CONFIRMAR, datos)

        fraccionado = ProductoFraccionado.objects.get(cod_producto="TOR001F")
        assert fraccionado.producto_origen.cod_producto == "TOR001"
        assert fraccionado.nombre == "Caja de tornillos 6x40 - a granel"
        # Una sola notificación, que nombra a los dos productos.
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de producto",
                "detalle": "Caja de tornillos 6x40 y Caja de tornillos 6x40 - a granel",
                "exito": True,
                "error": None,
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert (
            "productos &quot;caja de tornillos 6x40&quot; y "
            "&quot;caja de tornillos 6x40 - a granel&quot; registrados con éxito"
        ) in contenido

    def test_los_datos_opcionales_pueden_quedar_vacios(self, cliente, datos_paquete):
        """[CP-190]"""
        datos = formulario(
            datos_paquete,
            precio_compra=None,
            cant_stock=None,
            umbral_minimo=None,
            cant_reposicion=None,
        )

        enviar(cliente, URL_CONFIRMAR, datos)

        paquete = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        assert paquete.precio_compra == 0 and paquete.precio_venta == 0
        assert paquete.cant_stock == 0

    def test_los_codigos_se_convierten_a_mayusculas(self, cliente, datos_paquete):
        """[CP-191]"""
        datos = formulario(
            datos_paquete,
            cod_producto="tor001",
            es_fraccionable=True,
            cod_fraccionable="tor001f",
        )

        enviar(cliente, URL_CONFIRMAR, datos)

        assert ProductoEmpaquetado.objects.filter(cod_producto="TOR001").exists()
        assert ProductoFraccionado.objects.filter(cod_producto="TOR001F").exists()

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"nombre": None}, "nombre"),
            ({"cod_producto": None}, "cod_producto"),
            ({"cod_producto": "TOR 001"}, "cod_producto"),
            ({"marca": None}, "marca"),
            ({"tipo_medicion": None}, "tipo_medicion"),
            ({"cant_paquete": "0"}, "cant_paquete"),
            ({"precio_compra": "-1"}, "precio_compra"),
            ({"umbral_minimo": "2.5"}, "umbral_minimo"),
            ({"es_fraccionable": True, "cod_fraccionable": None}, "cod_fraccionable"),
            ({"es_fraccionable": True, "cod_fraccionable": "TOR001"}, "cod_fraccionable"),
            ({"cod_fraccionable": "TOR001F"}, "cod_fraccionable"),  # no es fraccionable
            ({"cant_paquete": "2.5"}, "cant_paquete"),  # se mide por unidades
            ({"precio_compra": "5000000000"}, "precio_compra"),  # venta: 11.200.000.000
            ({"cant_reposicion": "0"}, "cant_reposicion"),
            ({"cant_stock": "-1"}, "cant_stock"),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, datos_paquete, anuncios, cambios, campo
    ):
        """[CP-192]"""
        respuesta = enviar(cliente, URL_AGREGAR, formulario(datos_paquete, **cambios))

        assert campo in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        assert not Producto.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize("largo, valido", [(89, True), (90, False)])
    def test_largo_del_nombre(self, cliente, datos_paquete, largo, valido):
        """[CP-193]"""
        respuesta = enviar(cliente, URL_AGREGAR, formulario(datos_paquete, nombre="x" * largo))

        assert ("está seguro" in pagina(respuesta)) is valido
        if not valido:  # la confirmación no trae el formulario
            assert "nombre" in errores(respuesta)

    @pytest.mark.parametrize(
        "producto, codigo, nombre",
        [
            ("paquete", "TOR001", "caja de tornillos 6x40"),
            ("paquete_fraccionable", "CLV001F", "caja de clavos 2 pulgadas - a granel"),
        ],
    )
    def test_codigo_repetido_informa_el_producto_que_lo_tiene(
        self, request, cliente, datos_paquete, anuncios, producto, codigo, nombre
    ):
        """[CP-194]"""
        request.getfixturevalue(producto)
        datos = formulario(datos_paquete, cod_producto=codigo, nombre="Otro producto")

        respuesta = enviar(cliente, URL_AGREGAR, datos)

        error = " ".join(errores(respuesta)["cod_producto"]).lower()
        assert nombre in error and "b640" in error  # nombre y modelo
        assert not Producto.objects.filter(nombre="Otro producto").exists()
        assert anuncios == []

    def test_codigo_del_fraccionado_repetido(self, cliente, paquete, datos_paquete, anuncios):
        """[CP-195]"""
        datos = formulario(
            datos_paquete,
            cod_producto="CLV002",
            es_fraccionable=True,
            cod_fraccionable="TOR001",
        )

        respuesta = enviar(cliente, URL_AGREGAR, datos)

        assert "cod_fraccionable" in errores(respuesta)
        assert not Producto.objects.filter(cod_producto="CLV002").exists()
        assert anuncios == []

    def test_al_confirmar_los_datos_ya_no_son_validos(self, cliente, datos_paquete, anuncios):
        """[CP-196]"""
        datos = formulario(datos_paquete)
        enviar(cliente, URL_AGREGAR, datos)
        ProductoEmpaquetado.crear(**dict(datos_paquete, nombre="Registrado mientras tanto"))

        respuesta = enviar(cliente, URL_CONFIRMAR, datos)

        assert "HX-Refresh" not in respuesta.headers
        assert "cod_producto" in errores(respuesta)
        assert Producto.objects.filter(cod_producto="TOR001").count() == 1
        assert anuncios == []

    def test_falla_inesperada_al_registrar(self, cliente, usuario, datos_paquete, anuncios):
        """[CP-197]"""
        with patch.object(
            ProductoEmpaquetado, "save", side_effect=DatabaseError("conexión perdida")
        ):
            respuesta = enviar(cliente, URL_CONFIRMAR, formulario(datos_paquete))

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert not Producto.objects.exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de producto",
                "detalle": "Caja de tornillos 6x40",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-productos"')
