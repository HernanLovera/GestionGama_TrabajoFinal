"""
Pruebas de la pantalla de modificación de productos: empaquetado (CU-02) y
fraccionado (CU-05) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-02, CU-05, el DSS de CU-05, los contratos CO-03, CO-04, CO-07 y CO-08,
los DSD de CO-03 y CO-04, RF-01, RF-02, RF-06, RF-20, RF-21, RNF-10 y las decisiones
del autor D-58, D-59, D-61, D-62, D-110 a D-114 y D-179 (el stock no se
modifica a mano).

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

import html
import re
from decimal import Decimal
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
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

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
    "precio_compra",
    "cant_reposicion",
}
MODIFICABLES_FRACCIONADO = {"nombre"}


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
        "precio_compra": str(paquete.precio_compra),
        "cant_reposicion": str(paquete.cant_reposicion),
    }
    datos.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return datos


def datos_fraccionado(fraccionado, **cambios):
    """Los datos modificables del fraccionado, como los envía el navegador."""
    datos = {"nombre": fraccionado.nombre}
    datos.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return datos


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de modificar productos (D-110)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-02 y CU-05)."""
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


@pytest.fixture
def stanley(db):
    """Otra marca activa, para cambiarle la marca al producto."""
    return Marca.objects.create(nombre="Stanley")


# ############################################################################
# 12. MODIFICACIÓN DE PRODUCTOS (PANTALLA) — CU-02, CU-05, CO-03, CO-04, CO-07,
#     CO-08, D-58, D-59, D-61, D-62, D-110 a D-114, D-179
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

        respuesta = abrir(cliente, paquete)
        form = respuesta.context["form"]

        # Solo los datos modificables, completos con su información actual.
        assert set(form.fields) == MODIFICABLES_EMPAQUETADO
        assert 'name="cant_stock"' not in pagina(respuesta)  # el stock no se modifica
        assert form["nombre"].value() == "Caja de tornillos 6x40"
        assert str(form["marca"].value()) == str(paquete.marca.pk)
        assert str(form["categoria"].value()) == str(paquete.categoria.pk)
        assert Decimal(str(form["precio_compra"].value())) == Decimal("1000.00")
        assert Decimal(str(form["cant_reposicion"].value())) == 20
        # Las clasificaciones que se ofrecen son las activas.
        assert all(not opcion.baja for opcion in form.fields["categoria"].queryset)
        assert set(form.fields["marca"].queryset) == {paquete.marca}
        assert set(form.fields["modelo"].queryset) == {paquete.modelo}
        assert set(form.fields["tamano"].queryset) == {paquete.tamano}

    def test_formulario_del_fraccionado_con_sus_datos_actuales(self, cliente, fraccionado):
        """[CP-203]"""
        respuesta = abrir(cliente, fraccionado)
        form = respuesta.context["form"]

        assert set(form.fields) == MODIFICABLES_FRACCIONADO
        assert 'name="cant_stock"' not in pagina(respuesta)  # el stock no se modifica
        assert form["nombre"].value() == "Caja de clavos 2 pulgadas - a granel"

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
        datos = datos_empaquetado(paquete, nombre="Caja de tornillos 8x50", marca=stanley.pk)

        respuesta = enviar(cliente, URL_CANCELAR, paquete, datos)

        form = respuesta.context["form"]
        assert form["nombre"].value() == "Caja de tornillos 8x50"
        assert str(form["marca"].value()) == str(stanley.pk)
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"

    def test_confirmar_modifica_el_empaquetado(self, cliente, usuario, paquete, stanley, anuncios):
        """[CP-207]"""
        datos = datos_empaquetado(
            paquete,
            nombre="Caja de tornillos 8x50",
            marca=stanley.pk,
            precio_compra="2000.00",
            cant_reposicion="30",
            cant_stock="35",  # enviado aunque la pantalla no lo ofrece: se ignora
        )

        respuesta = enviar(cliente, URL_CONFIRMAR, paquete, datos)

        assert respuesta.headers.get("HX-Refresh") == "true"
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 8x50"
        assert paquete.marca == stanley
        assert paquete.cant_reposicion == 30
        assert paquete.cant_stock == 40  # el stock no cambia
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
        datos = datos_fraccionado(
            fraccionado,
            nombre="Clavos sueltos",
            cant_stock="15",  # enviado aunque la pantalla no lo ofrece: se ignora
        )

        respuesta = enviar(cliente, URL_CONFIRMAR, fraccionado, datos)

        assert respuesta.headers.get("HX-Refresh") == "true"
        fraccionado.refresh_from_db()
        assert fraccionado.nombre == "Clavos sueltos"
        assert fraccionado.cant_stock == 0  # el stock no cambia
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

    def test_un_dato_invalido_del_fraccionado_se_informa_en_su_campo(
        self, cliente, fraccionado, anuncios
    ):
        """[CP-213]"""
        respuesta = enviar(
            cliente, URL_GUARDAR, fraccionado, datos_fraccionado(fraccionado, nombre=None)
        )

        assert "nombre" in errores(respuesta)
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


class TestDatosControladosModificar:
    def test_cancelar_con_los_datos_validados(self, cliente, paquete, stanley, anuncios):
        """[CP-818] paso 1"""
        datos = datos_empaquetado(
            paquete,
            nombre="  Caja de tornillos 8x50  ",
            marca=stanley.pk,
            cant_reposicion="020",
        )

        respuesta = enviar(cliente, URL_CANCELAR, paquete, datos)

        form = respuesta.context["form"]
        assert not form.errors
        assert form["nombre"].value() == "Caja de tornillos 8x50"
        assert str(form["marca"].value()) == str(stanley.pk)
        assert str(form["cant_reposicion"].value()) == "20"
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert anuncios == []

    @pytest.mark.parametrize("campo, valor", [("precio_compra", "abc"), ("marca", 999999)])
    def test_cancelar_con_datos_alterados(self, cliente, paquete, anuncios, campo, valor):
        """[CP-818] paso 2"""
        datos = datos_empaquetado(paquete, **{campo: valor})

        respuesta = enviar(cliente, URL_CANCELAR, paquete, datos)

        assert set(errores(respuesta)) == {campo}
        assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert paquete.marca.nombre == "Bahco"
        assert anuncios == []

    @pytest.mark.parametrize(
        "nombre, mostrado, con_errores",
        [("  Clavos sueltos  ", "Clavos sueltos", set()), ("", None, {"nombre"})],
    )
    def test_cancelar_del_fraccionado(
        self, cliente, fraccionado, anuncios, nombre, mostrado, con_errores
    ):
        """[CP-818] paso 3"""
        respuesta = enviar(
            cliente, URL_CANCELAR, fraccionado, datos_fraccionado(fraccionado, nombre=nombre)
        )

        form = respuesta.context["form"]
        assert set(form.errors) == con_errores
        if mostrado:
            assert form["nombre"].value() == mostrado
        assert "está seguro" not in pagina(respuesta)
        fraccionado.refresh_from_db()
        assert fraccionado.nombre == "Caja de clavos 2 pulgadas - a granel"
        assert anuncios == []

    def test_la_confirmacion_lleva_los_datos_validados(self, cliente, paquete, stanley, anuncios):
        """[CP-823] paso 1"""
        datos = datos_empaquetado(
            paquete,
            nombre="  Caja de tornillos 8x50  ",
            marca=stanley.pk,
            cant_reposicion="020",
            cod_producto="XXX999",  # un dato que el formulario no tiene
        )

        respuesta = enviar(cliente, URL_GUARDAR, paquete, datos)

        assert "está seguro" in pagina(respuesta)
        assert ocultos(respuesta) == {
            "nombre": ["Caja de tornillos 8x50"],
            "marca": [str(stanley.pk)],
            "modelo": [str(paquete.modelo.pk)],
            "categoria": [str(paquete.categoria.pk)],
            "tamano": [str(paquete.tamano.pk)],
            "precio_compra": ["1000.00"],
            "cant_reposicion": ["20"],
        }
        paquete.refresh_from_db()
        assert paquete.nombre == "Caja de tornillos 6x40"
        assert anuncios == []

    def test_la_confirmacion_del_fraccionado_lleva_los_datos_validados(
        self, cliente, fraccionado, anuncios
    ):
        """[CP-823] paso 2"""
        datos = datos_fraccionado(fraccionado, nombre="  Clavos sueltos  ", cant_stock="15")

        respuesta = enviar(cliente, URL_GUARDAR, fraccionado, datos)

        assert "está seguro" in pagina(respuesta)
        assert ocultos(respuesta) == {"nombre": ["Clavos sueltos"]}
        fraccionado.refresh_from_db()
        assert fraccionado.nombre == "Caja de clavos 2 pulgadas - a granel"
        assert anuncios == []


# ############################################################################
# 24. MODIFICACIONES DE UN PRODUCTO DADO DE BAJA MIENTRAS TANTO — CU-02, CU-05;
#     D-531, D-535
# ############################################################################

NO_SE_PUEDE_MODIFICAR = "No se puede modificar: el producto está dado de baja."


def dado_de_baja_antes_de(clase, operacion, paquete):
    """
    Reemplaza la operación de la clase: justo antes de guardar, otro usuario
    da de baja el paquete con su fraccionado; después sigue la operación real
    (técnica de D-514).
    """
    original = getattr(clase, operacion)

    def otro_usuario_primero(producto, *args, **kwargs):
        Producto.objects.filter(pk__in=[paquete.pk, paquete.producto_fraccionado.pk]).update(
            baja=True
        )
        return original(producto, *args, **kwargs)

    return patch.object(clase, operacion, otro_usuario_primero)


class TestProductoDadoDeBajaAlConfirmar:
    def test_el_empaquetado_se_dio_de_baja(self, cliente, paquete_fraccionable, anuncios):
        """[CP-1029]"""
        paquete = paquete_fraccionable
        datos = datos_empaquetado(paquete, nombre="Caja de clavos 3 pulgadas")

        with dado_de_baja_antes_de(ProductoEmpaquetado, "modificar", paquete):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete, datos)

        assert "HX-Refresh" not in respuesta.headers
        assert respuesta.context["form"].non_field_errors() == [NO_SE_PUEDE_MODIFICAR]
        assert NO_SE_PUEDE_MODIFICAR.lower() in pagina(respuesta)
        paquete.refresh_from_db()
        assert (paquete.baja, paquete.nombre) == (True, "Caja de clavos 2 pulgadas")
        assert anuncios == []

    def test_el_fraccionado_se_dio_de_baja(self, cliente, paquete_fraccionable, anuncios):
        """[CP-1029]"""
        fraccionado = paquete_fraccionable.producto_fraccionado
        datos = datos_fraccionado(fraccionado, nombre="Clavos sueltos")

        with dado_de_baja_antes_de(ProductoFraccionado, "modificar", paquete_fraccionable):
            respuesta = enviar(cliente, URL_CONFIRMAR, fraccionado, datos)

        assert "HX-Refresh" not in respuesta.headers
        assert respuesta.context["form"].non_field_errors() == [NO_SE_PUEDE_MODIFICAR]
        assert NO_SE_PUEDE_MODIFICAR.lower() in pagina(respuesta)
        fraccionado.refresh_from_db()
        assert (fraccionado.baja, fraccionado.nombre) == (
            True,
            "Caja de clavos 2 pulgadas - a granel",
        )
        assert anuncios == []


# ############################################################################
# LOS NÚMEROS FUERA DE RANGO — D-699
# ############################################################################


@pytest.mark.django_db
class TestNumerosFueraDeRangoModificacion:
    @pytest.mark.parametrize(
        "campo, en_el_tope, fuera, mensaje",
        [
            (
                "precio_compra",
                "99999999.99",
                "100000000.00",
                "El precio de compra no puede superar 99.999.999,99.",
            ),
            (
                "cant_reposicion",
                "2147483647",
                "2147483648",
                "La cantidad de reposición no puede superar 2.147.483.647.",
            ),
        ],
        ids=["precio", "reposicion"],
    )
    def test_la_modificacion_con_numeros_fuera_de_rango(
        self, cliente, paquete, anuncios, campo, en_el_tope, fuera, mensaje
    ):
        """[CP-1305]"""
        en_tope = enviar(
            cliente, URL_GUARDAR, paquete, datos_empaquetado(paquete, **{campo: en_el_tope})
        )
        assert "está seguro" in pagina(en_tope)

        for valor in (fuera, "9" * 31):
            respuesta = enviar(
                cliente, URL_GUARDAR, paquete, datos_empaquetado(paquete, **{campo: valor})
            )
            assert errores(respuesta)[campo] == [mensaje], valor
            assert "está seguro" not in pagina(respuesta)
        paquete.refresh_from_db()
        assert (paquete.precio_compra, paquete.cant_reposicion) == (Decimal("1000.00"), 20)
        assert anuncios == []
