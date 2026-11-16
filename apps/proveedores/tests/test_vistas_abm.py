"""
Pruebas de las ventanas de alta, modificación y baja de proveedores (CU-28,
CU-29, CU-30) — Gestión Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX), y verifica lo que recibe
el usuario, lo que queda en la base y lo que se anuncia.

Fuentes: CU-28, CU-29, CU-30, CO-32 a CO-36 y sus DSS y DSD, RF-09, RF-20,
RF-21, RNF-10 y las decisiones del autor D-809 a D-823.

Los nombres de las direcciones, de los datos enviados y del formulario que la
ventana entrega a la plantilla son los de D-820.

Los permisos no se simulan: el gerente tiene los tres permisos (D-817); el
empleado no tiene ninguno de los tres. Fronteras simuladas (D-822):
  - pedidos: su punto de contacto (los pedidos pendientes del proveedor);
  - base de datos: para simular una falla inesperada, el guardado lanza
    DatabaseError.
"""

import html
import re
from contextlib import contextmanager
from unittest.mock import patch

import pytest
from django.core import mail
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.models import Proveedor
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import CONTRASENA, crear_usuario

from .conftest import guardar_consulta

URL_PROVEEDORES = "proveedores:proveedores"
URL_AGREGAR = "proveedores:agregar_proveedor"
URL_CONFIRMAR_ALTA = "proveedores:confirmar_agregar_proveedor"  # "Aceptar": pide la confirmación
URL_VOLVER_ALTA = "proveedores:volver_agregar_proveedor"  # "Cancelar" en la confirmación
URL_APLICAR_ALTA = "proveedores:aplicar_agregar_proveedor"  # "Aceptar" en la confirmación
URL_EDITAR = "proveedores:editar_proveedor"
URL_CONFIRMAR_EDICION = "proveedores:confirmar_editar_proveedor"
URL_VOLVER_EDICION = "proveedores:volver_editar_proveedor"
URL_APLICAR_EDICION = "proveedores:aplicar_editar_proveedor"
URL_BAJA = "proveedores:baja_proveedor"  # controla los pendientes y pide la confirmación
URL_APLICAR_BAJA = "proveedores:aplicar_baja_proveedor"  # "Aceptar", con la contraseña

# El punto de contacto con pedidos, donde lo usa el modelo (D-775).
PEDIDOS_PENDIENTES = "apps.proveedores.models.pedidos_pendientes_del_proveedor"

DATOS_VALIDOS = {
    "nombre_proveedor": "Distribuidora Pérez S.R.L.",
    "correo_proveedor": "ventas@perez.com.ar",
    "direccion_proveedor": "Av. San Martín 1234, Salta",
    "telefono_proveedor": "3874123456",
}
CONFIRMA_ALTA = (
    "¿está seguro de que quiere dar de alta al proveedor distribuidora pérez s.r.l. "
    "(ventas@perez.com.ar)?"
)
CONFIRMA_MODIFICACION = (
    "¿está seguro de que quiere modificar al proveedor distribuidora pérez s.r.l. "
    "(ventas@perez.com.ar)?"
)
CONFIRMA_BAJA = (
    "¿está seguro de que quiere dar de baja al proveedor distribuidora pérez s.r.l. "
    "(ventas@perez.com.ar)?"
)
AVISO_BAJA = (
    "el proveedor dejará de estar disponible para consultas de disponibilidad y pedidos, y sus "
    "catálogos dejarán de procesarse."
)
INCORRECTA = "la contraseña es incorrecta."
OBLIGATORIA = "la contraseña es obligatoria."


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, nombre, *args):
    """Pide una ventana desde la pantalla (pedido de HTMX)."""
    return cliente.get(reverse(nombre, args=args), HTTP_HX_REQUEST="true")


def enviar(cliente, nombre, datos, *args):
    """Envía un botón de una ventana (pedido de HTMX, sin recargar)."""
    return cliente.post(reverse(nombre, args=args), datos, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    """El HTML que recibe el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def errores(respuesta):
    """Errores del formulario que muestra la ventana, por campo."""
    return respuesta.context["form"].errors


def ocultos(respuesta):
    """Los datos que la confirmación reenvía ocultos hasta "Aceptar" (sin el token)."""
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)">', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados.setdefault(nombre, []).append(html.unescape(valor))
    return encontrados


def recarga(respuesta):
    """La respuesta pide recargar la pantalla de proveedores."""
    return respuesta.headers.get("HX-Refresh") == "true"


def lista(cliente):
    """El texto de la pantalla de proveedores al recargarse."""
    return texto(cliente.get(reverse(URL_PROVEEDORES)))


def datos_modificacion(proveedor, **cambios):
    """Los datos modificables del proveedor, como los envía el navegador."""
    datos = {
        "nombre_proveedor": proveedor.nombre_proveedor,
        "direccion_proveedor": proveedor.direccion_proveedor,
        "telefono_proveedor": proveedor.telefono_proveedor,
    }
    datos.update(cambios)
    return datos


def guardado(proveedor):
    """Los datos guardados del proveedor."""
    proveedor.refresh_from_db()
    return (
        proveedor.nombre_proveedor,
        proveedor.correo_proveedor,
        proveedor.direccion_proveedor,
        proveedor.telefono_proveedor,
        proveedor.baja,
    )


@contextmanager
def pedidos_pendientes(*codigos):
    """Simula el punto de contacto con pedidos: el proveedor tiene esos pedidos pendientes."""
    with patch(PEDIDOS_PENDIENTES, return_value=list(codigos)):
        yield


def fila(contenido, correo):
    """La fila de la tabla del proveedor con ese correo (el correo solo está en su fila)."""
    return next(f for f in re.findall(r"<tr\b.*?</tr>", contenido, re.S) if correo in f)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def gerente(db):
    """El gerente: tiene los tres permisos de las operaciones (D-817)."""
    return crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")


@pytest.fixture
def cliente(client, gerente):
    """Cliente de pruebas con una sesión iniciada por el gerente."""
    client.force_login(gerente)
    return client


@pytest.fixture
def cliente_empleado(db):
    """Cliente de pruebas con una sesión iniciada por un empleado: ve la lista, sin operar."""
    otro = Client()
    otro.force_login(
        crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")
    )
    return otro


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def perez(db):
    """El proveedor activo "Distribuidora Pérez S.R.L." (ventas@perez.com.ar)."""
    return Proveedor.crear(
        "Distribuidora Pérez S.R.L.",
        "ventas@perez.com.ar",
        "Av. San Martín 1234, Salta",
        "3874123456",
    )


@pytest.fixture
def gomez(db):
    """El proveedor "Ferretera Gómez" (pedidos@gomez.com), dado de baja."""
    gomez = Proveedor.crear("Ferretera Gómez", "pedidos@gomez.com", "", "")
    with pedidos_pendientes():
        return gomez.dar_baja()


# ############################################################################
# 1. ACCESO Y BOTONES — D-817, D-818, D-820
# ############################################################################


class TestAccesoOperacionesProveedores:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, perez):
        """[CP-1457]"""
        pedidos = [
            ("get", URL_AGREGAR, ()),
            ("post", URL_CONFIRMAR_ALTA, ()),
            ("post", URL_VOLVER_ALTA, ()),
            ("post", URL_APLICAR_ALTA, ()),
            ("get", URL_EDITAR, (perez.pk,)),
            ("post", URL_CONFIRMAR_EDICION, (perez.pk,)),
            ("post", URL_VOLVER_EDICION, (perez.pk,)),
            ("post", URL_APLICAR_EDICION, (perez.pk,)),
            ("get", URL_BAJA, (perez.pk,)),
            ("post", URL_APLICAR_BAJA, (perez.pk,)),
        ]
        antes = guardado(perez)
        nuevo = dict(DATOS_VALIDOS, correo_proveedor="otro@perez.com.ar", password=CONTRASENA)

        for metodo, nombre, args in pedidos:
            respuesta = getattr(client, metodo)(reverse(nombre, args=args), nuevo)
            assert respuesta.status_code == 302, nombre
            assert respuesta.url.startswith(reverse("usuarios:login")), nombre

        assert guardado(perez) == antes
        assert Proveedor.objects.count() == 1

    def test_botones_del_gerente_segun_el_estado(self, cliente, perez, gomez):
        """[CP-1458] paso 1"""
        contenido = pagina(cliente.get(reverse(URL_PROVEEDORES)))

        assert f'hx-get="{reverse(URL_AGREGAR)}"' in contenido
        activo = fila(contenido, "ventas@perez.com.ar")
        assert f'hx-get="{reverse(URL_EDITAR, args=[perez.pk])}"' in activo
        assert f'hx-get="{reverse(URL_BAJA, args=[perez.pk])}"' in activo
        assert 'aria-label="modificar a distribuidora pérez s.r.l."' in activo
        assert 'aria-label="dar de baja a distribuidora pérez s.r.l."' in activo
        # El proveedor inactivo no tiene los botones de modificar ni de dar de baja.
        inactivo = fila(contenido, "pedidos@gomez.com")
        assert "modificar a" not in inactivo and "dar de baja a" not in inactivo
        assert reverse(URL_EDITAR, args=[gomez.pk]) not in contenido
        assert reverse(URL_BAJA, args=[gomez.pk]) not in contenido

    def test_el_empleado_no_ve_los_botones(self, cliente_empleado, perez):
        """[CP-1458] paso 2"""
        contenido = pagina(cliente_empleado.get(reverse(URL_PROVEEDORES)))

        assert "agregar proveedor" not in contenido
        assert reverse(URL_AGREGAR) not in contenido
        activo = fila(contenido, "ventas@perez.com.ar")
        assert "modificar a" not in activo and "dar de baja a" not in activo

    def test_sin_el_permiso_se_informa_que_no_tiene_acceso(self, cliente_empleado, perez, anuncios):
        """[CP-1459]"""
        antes = guardado(perez)
        nuevo = dict(DATOS_VALIDOS, correo_proveedor="otro@perez.com.ar")
        modificados = datos_modificacion(perez, nombre_proveedor="Pérez Mayorista")
        pedidos = [
            lambda: pedir(cliente_empleado, URL_AGREGAR),
            lambda: enviar(cliente_empleado, URL_CONFIRMAR_ALTA, nuevo),
            lambda: enviar(cliente_empleado, URL_VOLVER_ALTA, nuevo),
            lambda: enviar(cliente_empleado, URL_APLICAR_ALTA, nuevo),
            lambda: pedir(cliente_empleado, URL_EDITAR, perez.pk),
            lambda: enviar(cliente_empleado, URL_CONFIRMAR_EDICION, modificados, perez.pk),
            lambda: enviar(cliente_empleado, URL_VOLVER_EDICION, modificados, perez.pk),
            lambda: enviar(cliente_empleado, URL_APLICAR_EDICION, modificados, perez.pk),
            lambda: pedir(cliente_empleado, URL_BAJA, perez.pk),
            lambda: enviar(cliente_empleado, URL_APLICAR_BAJA, {"password": CONTRASENA}, perez.pk),
        ]

        with pedidos_pendientes():
            for numero, hacer_pedido in enumerate(pedidos):
                respuesta = hacer_pedido()
                assert "no tiene acceso" in texto(respuesta), numero
                assert not recarga(respuesta), numero

        assert guardado(perez) == antes
        assert Proveedor.objects.count() == 1
        assert anuncios == []


# ############################################################################
# 2. ALTA DE PROVEEDOR — CU-28, CO-32, D-809, D-811, D-814 a D-816, D-820, D-821
# ############################################################################


class TestAltaDeProveedor:
    def test_el_formulario_del_alta(self, cliente):
        """[CP-1460]"""
        respuesta = pedir(cliente, URL_AGREGAR)

        contenido = texto(respuesta)
        assert "agregar proveedor" in contenido
        for etiqueta in [
            "nombre:",
            "correo electrónico:",
            "dirección (opcional):",
            "teléfono (opcional):",
        ]:
            assert etiqueta in contenido, etiqueta
        assert "aceptar" in contenido and "cancelar" in contenido
        form = respuesta.context["form"]
        # Los datos del proveedor, el catálogo y la referencia a su archivo temporal (D-836).
        assert list(form.fields) == list(DATOS_VALIDOS) + ["archivo_excel", "catalogo_temporal"]
        assert all(not form[campo].value() for campo in form.fields)

    def test_aceptar_pide_la_confirmacion_sin_registrar(self, cliente, anuncios):
        """[CP-1461]"""
        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, DATOS_VALIDOS)

        contenido = texto(respuesta)
        assert CONFIRMA_ALTA in contenido
        assert "aceptar" in contenido and "cancelar" in contenido
        assert not Proveedor.objects.exists()
        assert anuncios == []

    def test_la_confirmacion_lleva_los_datos_validados(self, cliente):
        """[CP-1462]"""
        datos = dict(
            DATOS_VALIDOS,
            nombre_proveedor="  Distribuidora Pérez S.R.L.  ",
            telefono_proveedor=" 3874123456 ",
        )
        datos["baja"] = "1"  # un dato que el formulario no tiene

        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, datos)

        assert ocultos(respuesta) == {campo: [valor] for campo, valor in DATOS_VALIDOS.items()}

    def test_sin_telefono_ni_direccion(self, cliente, gerente, anuncios):
        """[CP-1463]"""
        datos = dict(DATOS_VALIDOS, direccion_proveedor="", telefono_proveedor="   ")

        confirmacion = enviar(cliente, URL_CONFIRMAR_ALTA, datos)
        respuesta = enviar(cliente, URL_APLICAR_ALTA, datos)

        assert CONFIRMA_ALTA in texto(confirmacion)
        assert recarga(respuesta)
        assert guardado(Proveedor.objects.get()) == (
            "Distribuidora Pérez S.R.L.",
            "ventas@perez.com.ar",
            "",
            "",
            False,
        )

    def test_cancelar_de_la_confirmacion_valida_los_datos(self, cliente, anuncios):
        """[CP-1464]"""
        valido = enviar(
            cliente,
            URL_VOLVER_ALTA,
            dict(DATOS_VALIDOS, nombre_proveedor="  Distribuidora Pérez S.R.L.  "),
        )
        alterado = enviar(cliente, URL_VOLVER_ALTA, dict(DATOS_VALIDOS, correo_proveedor="x@"))

        form = valido.context["form"]
        assert not form.errors
        assert form["nombre_proveedor"].value() == "Distribuidora Pérez S.R.L."
        assert "está seguro" not in texto(valido)
        assert set(errores(alterado)) == {"correo_proveedor"}
        assert "está seguro" not in texto(alterado)
        assert not Proveedor.objects.exists()
        assert anuncios == []

    def test_aceptar_registra_y_anuncia(self, cliente, gerente, anuncios):
        """[CP-1465]"""
        respuesta = enviar(cliente, URL_APLICAR_ALTA, DATOS_VALIDOS)

        assert recarga(respuesta)
        assert guardado(Proveedor.objects.get()) == tuple(DATOS_VALIDOS.values()) + (False,)
        assert mail.outbox == []
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Alta de proveedor",
                "detalle": "Distribuidora Pérez S.R.L.",
                "exito": True,
                "error": None,
            }
        ]
        assert 'proveedor "distribuidora pérez s.r.l." registrado con éxito.' in lista(cliente)

    @pytest.mark.parametrize(
        "campo, valor, mensaje",
        [
            ("nombre_proveedor", "", "El nombre es obligatorio."),
            ("correo_proveedor", "", "El correo es obligatorio."),
            (
                "correo_proveedor",
                "ventas@localhost",
                "El correo debe tener el formato nombre@dominio.extensión.",
            ),
            (
                "telefono_proveedor",
                "387-4123456",
                "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
            ),
            ("direccion_proveedor", "d" * 81, "La dirección no puede superar los 80 caracteres."),
            (
                "correo_proveedor",
                "PEDIDOS@gomez.com",
                'Ya existe un proveedor con ese correo: "Ferretera Gómez" (dado de baja).',
            ),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, gomez, anuncios, campo, valor, mensaje
    ):
        """[CP-1466]"""
        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS_VALIDOS, **{campo: valor}))

        assert errores(respuesta) == {campo: [mensaje]}
        assert "está seguro" not in texto(respuesta)
        assert list(Proveedor.objects.values_list("correo_proveedor", flat=True)) == [
            "pedidos@gomez.com"
        ]
        assert anuncios == []

    def test_al_aceptar_los_datos_ya_no_son_validos(self, cliente, anuncios):
        """[CP-1467]"""
        enviar(cliente, URL_CONFIRMAR_ALTA, DATOS_VALIDOS)
        Proveedor.crear("Otro Pérez", "Ventas@Perez.com.ar", "", "")

        respuesta = enviar(cliente, URL_APLICAR_ALTA, DATOS_VALIDOS)

        assert not recarga(respuesta)
        assert errores(respuesta) == {
            "correo_proveedor": ['Ya existe un proveedor con ese correo: "Otro Pérez".']
        }
        assert list(Proveedor.objects.values_list("nombre_proveedor", flat=True)) == ["Otro Pérez"]
        assert anuncios == []

    def test_falla_inesperada_al_registrar(self, cliente, gerente, anuncios):
        """[CP-1468]"""
        with patch.object(Proveedor, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_APLICAR_ALTA, DATOS_VALIDOS)

        assert recarga(respuesta)
        assert not Proveedor.objects.exists()
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Alta de proveedor",
                "detalle": "Distribuidora Pérez S.R.L.",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert "no se pudo registrar el proveedor." in lista(cliente)


# ############################################################################
# 3. MODIFICACIÓN DE PROVEEDOR — CU-29, CO-33, CO-34, D-810, D-814 a D-816,
#    D-819, D-820
# ############################################################################


class TestModificacionDeProveedor:
    def test_el_formulario_con_los_datos_actuales(self, cliente, perez):
        """[CP-1469]"""
        respuesta = pedir(cliente, URL_EDITAR, perez.pk)

        contenido = texto(respuesta)
        assert "modificar proveedor" in contenido
        assert "correo" not in contenido
        for etiqueta in ["nombre:", "dirección (opcional):", "teléfono (opcional):"]:
            assert etiqueta in contenido, etiqueta
        assert "aceptar" in contenido and "cancelar" in contenido
        form = respuesta.context["form"]
        assert {campo: form[campo].value() for campo in form.fields} == {
            "nombre_proveedor": "Distribuidora Pérez S.R.L.",
            "direccion_proveedor": "Av. San Martín 1234, Salta",
            "telefono_proveedor": "3874123456",
            "archivo_excel": None,
            "catalogo_temporal": None,
        }

    def test_proveedor_inexistente_o_dado_de_baja(self, cliente, gomez, anuncios):
        """[CP-1470]"""
        antes = guardado(gomez)
        datos = {
            "nombre_proveedor": "Gómez Hnos.",
            "direccion_proveedor": "",
            "telefono_proveedor": "",
            "password": CONTRASENA,
        }
        with pedidos_pendientes():
            for pk, mensaje in [
                (999999, "el proveedor no existe."),
                (gomez.pk, "el proveedor ya está dado de baja."),
            ]:
                respuestas = [
                    pedir(cliente, URL_EDITAR, pk),
                    enviar(cliente, URL_CONFIRMAR_EDICION, datos, pk),
                    enviar(cliente, URL_VOLVER_EDICION, datos, pk),
                    enviar(cliente, URL_APLICAR_EDICION, datos, pk),
                    pedir(cliente, URL_BAJA, pk),
                    enviar(cliente, URL_APLICAR_BAJA, datos, pk),
                ]
                for numero, respuesta in enumerate(respuestas):
                    assert mensaje in texto(respuesta), (pk, numero)
                    assert not recarga(respuesta), (pk, numero)

        assert guardado(gomez) == antes
        assert anuncios == []

    def test_aceptar_pide_la_confirmacion(self, cliente, perez, anuncios):
        """[CP-1471]"""
        antes = guardado(perez)
        datos = datos_modificacion(
            perez,
            nombre_proveedor="  Pérez Mayorista  ",
            correo_proveedor="otro@perez.com.ar",  # un dato que el formulario no tiene
        )

        respuesta = enviar(cliente, URL_CONFIRMAR_EDICION, datos, perez.pk)

        assert CONFIRMA_MODIFICACION in texto(respuesta)
        assert ocultos(respuesta) == {
            "nombre_proveedor": ["Pérez Mayorista"],
            "direccion_proveedor": ["Av. San Martín 1234, Salta"],
            "telefono_proveedor": ["3874123456"],
        }
        assert guardado(perez) == antes
        assert anuncios == []

    def test_cancelar_de_la_confirmacion_valida_los_datos(self, cliente, perez, anuncios):
        """[CP-1472]"""
        antes = guardado(perez)

        valido = enviar(
            cliente,
            URL_VOLVER_EDICION,
            datos_modificacion(perez, nombre_proveedor="  Pérez Mayorista  "),
            perez.pk,
        )
        alterado = enviar(
            cliente,
            URL_VOLVER_EDICION,
            datos_modificacion(perez, telefono_proveedor="abc"),
            perez.pk,
        )

        form = valido.context["form"]
        assert not form.errors
        assert form["nombre_proveedor"].value() == "Pérez Mayorista"
        assert "está seguro" not in texto(valido)
        assert set(errores(alterado)) == {"telefono_proveedor"}
        assert "está seguro" not in texto(alterado)
        assert guardado(perez) == antes
        assert anuncios == []

    def test_aceptar_modifica_y_anuncia(self, cliente, gerente, perez, anuncios):
        """[CP-1473]"""
        datos = {
            "nombre_proveedor": "Pérez Mayorista",
            "direccion_proveedor": "",
            "telefono_proveedor": "3885999888",
        }

        respuesta = enviar(cliente, URL_APLICAR_EDICION, datos, perez.pk)

        assert recarga(respuesta)
        assert guardado(perez) == (
            "Pérez Mayorista",
            "ventas@perez.com.ar",
            "",
            "3885999888",
            False,
        )
        assert mail.outbox == []
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Modificación de proveedor",
                "detalle": "Pérez Mayorista",
                "exito": True,
                "error": None,
            }
        ]
        assert 'proveedor "pérez mayorista" modificado con éxito.' in lista(cliente)

    @pytest.mark.parametrize(
        "campo, valor, mensaje",
        [
            ("nombre_proveedor", "   ", "El nombre es obligatorio."),
            ("nombre_proveedor", "n" * 51, "El nombre no puede superar los 50 caracteres."),
            (
                "telefono_proveedor",
                "387412345",
                "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones.",
            ),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, perez, anuncios, campo, valor, mensaje
    ):
        """[CP-1474]"""
        antes = guardado(perez)

        respuesta = enviar(
            cliente, URL_CONFIRMAR_EDICION, datos_modificacion(perez, **{campo: valor}), perez.pk
        )

        assert errores(respuesta) == {campo: [mensaje]}
        assert "está seguro" not in texto(respuesta)
        assert guardado(perez) == antes
        assert anuncios == []

    def test_al_aceptar_el_proveedor_ya_fue_dado_de_baja(self, cliente, perez, anuncios):
        """[CP-1475]"""
        datos = datos_modificacion(perez, nombre_proveedor="Pérez Mayorista")
        enviar(cliente, URL_CONFIRMAR_EDICION, datos, perez.pk)
        with pedidos_pendientes():
            Proveedor.objects.get(pk=perez.pk).dar_baja()

        respuesta = enviar(cliente, URL_APLICAR_EDICION, datos, perez.pk)

        assert not recarga(respuesta)
        assert "el proveedor ya está dado de baja." in texto(respuesta)
        assert guardado(perez)[0] == "Distribuidora Pérez S.R.L."
        assert anuncios == []

    def test_falla_inesperada_al_modificar(self, cliente, gerente, perez, anuncios):
        """[CP-1476]"""
        antes = guardado(perez)
        datos = datos_modificacion(perez, nombre_proveedor="Pérez Mayorista")

        with patch.object(Proveedor, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_APLICAR_EDICION, datos, perez.pk)

        assert recarga(respuesta)
        assert guardado(perez) == antes
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Modificación de proveedor",
                "detalle": "Pérez Mayorista",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert "no se pudo modificar el proveedor." in lista(cliente)


# ############################################################################
# 4. BAJA DE PROVEEDOR — CU-30, CO-35, CO-36, D-812 a D-816, D-819
# ############################################################################


class TestBajaDeProveedor:
    def test_la_confirmacion_con_la_contrasena(self, cliente, perez, anuncios):
        """[CP-1477]"""
        with pedidos_pendientes():
            respuesta = pedir(cliente, URL_BAJA, perez.pk)

        contenido = texto(respuesta)
        assert CONFIRMA_BAJA in contenido
        assert AVISO_BAJA in contenido
        assert "confirmar contraseña" in contenido
        crudo = pagina(respuesta)
        assert re.search(r'<input\b[^>]*type="password"[^>]*name="password"', crudo)
        url = re.escape(reverse(URL_APLICAR_BAJA, args=[perez.pk]))
        assert re.search(rf'<form\b[^>]*hx-post="{url}"', crudo)
        cancelar = re.search(r"<button\b([^>]*)>\s*cancelar", crudo)
        assert cancelar and 'type="button"' in cancelar.group(1)
        assert "hx-" not in cancelar.group(1)
        assert guardado(perez)[4] is False
        assert anuncios == []

    def test_con_pendientes_se_avisa_sin_pedir_la_confirmacion(self, cliente, perez, anuncios):
        """[CP-1478]"""
        guardar_consulta(4, "Pendiente", [perez])

        with pedidos_pendientes("PED-00000007"):
            respuesta = pedir(cliente, URL_BAJA, perez.pk)

        contenido = texto(respuesta)
        assert (
            "el proveedor tiene pedidos o consultas de disponibilidad pendientes: "
            "ped-00000007, con-00000004." in contenido
        )
        assert "está seguro" not in contenido
        assert reverse(URL_APLICAR_BAJA, args=[perez.pk]) not in pagina(respuesta)
        assert 'type="password"' not in pagina(respuesta)
        assert guardado(perez)[4] is False
        assert anuncios == []

    def test_la_contrasena_incorrecta_o_vacia(self, cliente, perez, anuncios):
        """[CP-1479]"""
        with pedidos_pendientes():
            for password, mensaje in (
                ("Otra#2026", INCORRECTA),
                (None, OBLIGATORIA),
                ("", OBLIGATORIA),
            ):
                datos = {} if password is None else {"password": password}
                respuesta = enviar(cliente, URL_APLICAR_BAJA, datos, perez.pk)
                assert mensaje in texto(respuesta), password
                assert CONFIRMA_BAJA in texto(respuesta), password
                assert not recarga(respuesta), password

        assert guardado(perez)[4] is False
        assert anuncios == []

    def test_aceptar_da_de_baja_y_anuncia(self, cliente, gerente, perez, anuncios):
        """[CP-1480]"""
        guardar_consulta(2, "Finalizada", [perez])
        antes = guardado(perez)

        with pedidos_pendientes():
            respuesta = enviar(cliente, URL_APLICAR_BAJA, {"password": CONTRASENA}, perez.pk)

        assert recarga(respuesta)
        assert guardado(perez) == antes[:4] + (True,)
        assert mail.outbox == []
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Baja de proveedor",
                "detalle": "Distribuidora Pérez S.R.L.",
                "exito": True,
                "error": None,
            }
        ]
        recargada = pagina(cliente.get(reverse(URL_PROVEEDORES)))
        assert 'proveedor "distribuidora pérez s.r.l." dado de baja con éxito.' in html.unescape(
            recargada
        )
        suya = fila(recargada, "ventas@perez.com.ar")
        assert "inactivo" in suya
        assert reverse(URL_EDITAR, args=[perez.pk]) not in suya
        assert reverse(URL_BAJA, args=[perez.pk]) not in suya

    def test_lo_que_impide_la_baja_se_informa_al_aceptar(self, cliente, perez, anuncios):
        """[CP-1481]"""
        with pedidos_pendientes():
            pedir(cliente, URL_BAJA, perez.pk)
        guardar_consulta(5, "Pendiente", [perez])

        with pedidos_pendientes():
            respuesta = enviar(cliente, URL_APLICAR_BAJA, {"password": CONTRASENA}, perez.pk)

        assert not recarga(respuesta)
        assert (
            "el proveedor tiene pedidos o consultas de disponibilidad pendientes: con-00000005."
            in texto(respuesta)
        )
        assert guardado(perez)[4] is False
        assert anuncios == []

    def test_falla_inesperada_al_dar_de_baja(self, cliente, gerente, perez, anuncios):
        """[CP-1482]"""
        with (
            pedidos_pendientes(),
            patch.object(Proveedor, "save", side_effect=DatabaseError("conexión perdida")),
        ):
            respuesta = enviar(cliente, URL_APLICAR_BAJA, {"password": CONTRASENA}, perez.pk)

        assert recarga(respuesta)
        assert guardado(perez)[4] is False
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Baja de proveedor",
                "detalle": "Distribuidora Pérez S.R.L.",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert "no se pudo dar de baja el proveedor." in lista(cliente)


# ############################################################################
# 5. DATOS ALTERADOS AL ACEPTAR — D-809, D-810, D-820
# ############################################################################


class TestDatosAlteradosAlAceptar:
    def test_aceptar_con_datos_alterados(self, cliente, perez):
        """[CP-1483]"""
        invalido = enviar(
            cliente,
            URL_APLICAR_ALTA,
            dict(DATOS_VALIDOS, correo_proveedor="x@localhost"),
        )
        con_dato_de_mas = enviar(
            cliente,
            URL_APLICAR_ALTA,
            dict(DATOS_VALIDOS, correo_proveedor="nuevo@proveedor.com", baja="1"),
        )
        modificacion = enviar(
            cliente,
            URL_APLICAR_EDICION,
            datos_modificacion(perez, correo_proveedor="cambiado@perez.com.ar", baja="1"),
            perez.pk,
        )
        telefono_invalido = enviar(
            cliente,
            URL_APLICAR_EDICION,
            datos_modificacion(perez, telefono_proveedor="abc"),
            perez.pk,
        )

        assert set(errores(invalido)) == {"correo_proveedor"}
        assert not Proveedor.objects.filter(correo_proveedor="x@localhost").exists()
        assert recarga(con_dato_de_mas)
        assert Proveedor.objects.get(correo_proveedor="nuevo@proveedor.com").baja is False
        assert recarga(modificacion)
        assert guardado(perez)[1] == "ventas@perez.com.ar"
        assert guardado(perez)[4] is False
        assert not recarga(telefono_invalido)
        assert set(errores(telefono_invalido)) == {"telefono_proveedor"}
        assert guardado(perez)[3] == "3874123456"
