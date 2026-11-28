"""
Pruebas de Mi cuenta (paso 9 del módulo de usuarios) — Gestión Gama.

Pruebas de integración: piden la consulta de la cuenta propia, el formulario de
sus datos, la confirmación, su Cancelar y su Aceptar con el cliente de pruebas
de Django, como lo hace HTMX, y verifican lo que recibe el usuario, los datos
de la cuenta y el anuncio.

Fuentes: CU-45, CU-43, CO-51, CO-54, los DSS de CU-43 y CU-45, el DSD de
CO-54, RF-18 y las decisiones del autor D-666 a D-674
(docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-562, D-566,
D-571, D-587, D-595, D-650 y D-662.

Del código existente se toman solo los nombres de las URL del inicio de
sesión, de la pantalla sin pantallas, del inventario, de los clientes y de la
baja de un usuario, la señal de los anuncios, los modelos de roles y de
usuarios y los ayudantes de las pruebas. Los nombres nuevos son los aprobados
(D-674): las direcciones usuarios:mi_cuenta, usuarios:editar_mi_cuenta,
usuarios:confirmar_mi_cuenta, usuarios:volver_mi_cuenta y
usuarios:aplicar_mi_cuenta, sin id, y los datos con los nombres del modelo
relacional.
"""

import html
import re
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.models import Usuario

from .ayudantes import CONTRASENA, crear_usuario
from .conftest import rol_nuevo

URL_LOGIN = "usuarios:login"
URL_SIN_ROL = "usuarios:sin_rol"
URL_INVENTARIO = "inventario:inventario"
URL_CLIENTES = "clientes:clientes"
URL_APLICAR_BAJA = "usuarios:aplicar_baja_usuario"
URL_MI_CUENTA = "usuarios:mi_cuenta"  # la consulta
URL_EDITAR = "usuarios:editar_mi_cuenta"  # Modificar datos: el formulario
URL_CONFIRMAR = "usuarios:confirmar_mi_cuenta"  # Confirmar
URL_VOLVER = "usuarios:volver_mi_cuenta"  # Cancelar de la confirmación
URL_APLICAR = "usuarios:aplicar_mi_cuenta"  # Aceptar de la confirmación

PREGUNTA = "¿Está seguro de que quiere modificar sus datos?"
EXITO = "Datos de la cuenta modificados con éxito."
FALLA = "No se pudieron modificar los datos de la cuenta."
TELEFONO_INVALIDO = "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones."

CAMPOS = ("nombre_usuario", "apellido_usuario", "telefono_usuario", "direccion_usuario")
NUEVOS = {
    "nombre_usuario": "Juan Carlos",
    "apellido_usuario": "Pérez",
    "telefono_usuario": "3874999888",
    "direccion_usuario": "San Martín 45",
}
LISTA_NUEVOS = (
    "Nombre: Juan Carlos",
    "Apellido: Pérez",
    "Teléfono: 3874999888",
    "Dirección: San Martín 45",
)


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """Lo que se lee en la respuesta, con los espacios seguidos juntados en uno."""
    return re.sub(r"\s+", " ", html.unescape(respuesta.content.decode()))


def sin_etiquetas(contenido):
    """El texto sin las etiquetas HTML, con los espacios seguidos juntados en uno."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", contenido))).strip()


def boton_de_mi_cuenta(contenido):
    """El botón del menú que pide Mi cuenta: (su etiqueta de apertura, su texto)."""
    destino = f'hx-get="{reverse(URL_MI_CUENTA)}"'
    for boton in re.finditer(r"(<button\b[^>]*>)(.*?)</button>", contenido, re.DOTALL):
        if destino in boton.group(1):
            return boton.group(1), sin_etiquetas(boton.group(2))
    return None


def campo(contenido, nombre):
    """La etiqueta <input> del campo con ese nombre, o None."""
    encontrado = re.search(rf'<input\b[^>]*\bname="{nombre}"[^>]*>', contenido)
    return encontrado.group(0) if encontrado else None


def consulta(client):
    return client.get(reverse(URL_MI_CUENTA), HTTP_HX_REQUEST="true")


def formulario(client):
    return client.get(reverse(URL_EDITAR), HTTP_HX_REQUEST="true")


def enviar(client, url, datos):
    return client.post(reverse(url), datos, HTTP_HX_REQUEST="true")


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def datos_de(usuario):
    """Los datos guardados del usuario, con sus roles."""
    usuario = Usuario.objects.get(pk=usuario.pk)
    return {
        "nombre": usuario.nombre_usuario,
        "apellido": usuario.apellido_usuario,
        "dni": usuario.dni_usuario,
        "correo": usuario.correo_usuario,
        "telefono": usuario.telefono_usuario,
        "direccion": usuario.direccion_usuario,
        "estado": usuario.estado,
        "baja": usuario.baja,
        "roles": {rol.nombre_rol for rol in usuario.roles.all()},
    }


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def gerente(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Ricardo",
        apellido_usuario="Lovera",
        dni_usuario="11222333",
    )


@pytest.fixture
def cajero(db):
    return rol_nuevo("Cajero", "ventas.ver_ventas")


@pytest.fixture
def vendedor(db):
    """Un rol que puede ver las ventas pero no la pantalla de clientes."""
    return rol_nuevo("Vendedor", "ventas.ver_ventas")


@pytest.fixture
def perez(db, cajero, gerente):
    return crear_usuario(
        roles=[Rol.objects.get(pk=2), cajero],
        nombre_usuario="Juan",
        apellido_usuario="Pérez",
        dni_usuario="30123456",
        correo_usuario="juan@gama.com",
        telefono_usuario="3874123456",
        direccion_usuario="Av. Belgrano 1250, Salta",
    )


@pytest.fixture
def benitez(db):
    return crear_usuario(
        nombre_usuario="Carlos",
        apellido_usuario="Benítez",
        dni_usuario="31555666",
        correo_usuario="carlos@gama.com",
    )


@pytest.fixture
def cliente(client, perez):
    """El navegador con la sesión de Juan Pérez."""
    client.force_login(perez)
    return client


ANTES = {
    "nombre": "Juan",
    "apellido": "Pérez",
    "dni": "30123456",
    "correo": "juan@gama.com",
    "telefono": "3874123456",
    "direccion": "Av. Belgrano 1250, Salta",
    "estado": "Activo",
    "baja": False,
    "roles": {"Cajero", "Empleado"},
}


# ############################################################################
# 12. MI CUENTA
# ############################################################################


@pytest.mark.django_db
class TestLaConsulta:
    def test_el_boton_mi_cuenta(self, client, perez, benitez, vendedor):
        """[CP-1264]"""
        client.force_login(perez)
        boton = boton_de_mi_cuenta(client.get(reverse(URL_INVENTARIO)).content.decode())
        assert boton, "inventario"
        assert 'title="Mi cuenta"' in boton[0]
        assert "Juan Pérez" in boton[1]

        client.force_login(benitez)
        boton = boton_de_mi_cuenta(client.get(reverse(URL_SIN_ROL)).content.decode())
        assert boton, "sin pantallas"
        assert 'title="Mi cuenta"' in boton[0]
        assert "Carlos Benítez" in boton[1]

        perez.roles.set([vendedor])
        client.force_login(perez)
        respuesta = client.get(reverse(URL_CLIENTES))
        assert "No tiene acceso a" in texto(respuesta)
        boton = boton_de_mi_cuenta(respuesta.content.decode())
        assert boton, "sin acceso"
        assert 'title="Mi cuenta"' in boton[0]
        assert "Juan Pérez" in boton[1]

    def test_la_consulta(self, cliente, perez):
        """[CP-1265]"""
        respuesta = consulta(cliente)

        assert respuesta.status_code == 200
        crudo = respuesta.content.decode()
        contenido = sin_etiquetas(crudo)
        assert re.search(r'class="modal-titulo"[^>]*>\s*Mi cuenta\s*<', crudo)
        cerrar = re.search(r'<button\b([^>]*)class="modal-cerrar"([^>]*)>', crudo)
        assert cerrar
        assert 'onclick="cerrarModal()"' in cerrar.group(0)
        assert re.search(r'class="mi-cuenta-nombre"[^>]*>\s*Juan Pérez\s*<', crudo)
        # El enlace a la ida a Google, sin HTMX: se sale del sistema hacia Google (D-754).
        google = re.search(r'<a\b([^>]*class="mi-cuenta-google"[^>]*)>(.*?)</a>', crudo, re.S)
        assert google
        assert "Vincular cuenta de Google" in sin_etiquetas(google.group(2))
        assert f'href="{reverse("usuarios:vincular_con_google")}"' in google.group(1)
        assert "hx-" not in google.group(1)

        datos = re.findall(
            r'<div class="mi-cuenta-dato">\s*<span>([^<]*)</span>\s*'
            r'<p class="mi-cuenta-valor">([^<]*)</p>',
            crudo,
        )
        assert [(etiqueta, html.unescape(valor).strip()) for etiqueta, valor in datos] == [
            ("DNI", "30.123.456"),
            ("Dirección", "Av. Belgrano 1250, Salta"),
            ("Teléfono", "3874123456"),
            ("Correo", "juan@gama.com"),
        ]
        roles = re.search(r'<ul class="mi-cuenta-roles">(.*?)</ul>', crudo, re.S)
        assert roles
        assert [r.strip() for r in re.findall(r"<li>([^<]*)</li>", roles.group(1))] == [
            "Cajero",
            "Empleado",
        ]
        assert "Contraseña" not in contenido
        assert Usuario.objects.get(pk=perez.pk).password not in crudo

        modificar = re.search(r"<button\b([^>]*)>\s*Modificar datos", crudo)
        assert modificar
        assert f'hx-get="{reverse(URL_EDITAR)}"' in modificar.group(1)
        assert not re.search(r"<button\b[^>]*>\s*Cerrar\s*</button>", crudo)

    def test_la_consulta_sin_roles(self, client, benitez):
        """[CP-1265] paso 2"""
        client.force_login(benitez)
        crudo = consulta(client).content.decode()

        roles = re.search(r'<ul class="mi-cuenta-roles">(.*?)</ul>', crudo, re.S)
        assert roles
        assert [r.strip() for r in re.findall(r"<li>([^<]*)</li>", roles.group(1))] == [
            "Sin roles asignados."
        ]

    def test_la_pestana(self, cliente, perez):
        """[CP-1303]"""
        crudo = consulta(cliente).content.decode()

        # Una sola pestaña, abierta, que al tocarla llama a la función con su panel.
        pestanas = re.findall(
            r'<button type="button" class="mi-cuenta-pestana( activa)?"\s+'
            r'data-panel="([^"]+)"\s+onclick="mostrarPestanaMiCuenta\(this\)">\s*([^<]*?)\s*</button>',
            crudo,
        )
        assert [(texto_pestana, bool(activa)) for activa, _, texto_pestana in pestanas] == [
            ("Mi cuenta", True),
        ]
        ((_, mi_cuenta, _),) = pestanas

        # Su panel, a la vista (sin hidden), con los datos de la cuenta.
        abierto = re.search(rf'<div class="mi-cuenta-panel" id="{mi_cuenta}">', crudo)
        assert abierto
        assert "mi-cuenta-datos" in crudo[abierto.end() :]

        # La función marca la pestaña tocada y muestra solo su panel, sin ir al servidor.
        funcion = re.search(
            r"function mostrarPestanaMiCuenta\(boton\) \{(.*?)\n        \}", crudo, re.S
        )
        assert funcion
        cuerpo = funcion.group(1)
        assert 'document.querySelectorAll(".mi-cuenta-pestana")' in cuerpo
        assert "const activa = pestana === boton;" in cuerpo
        assert 'pestana.classList.toggle("activa", activa);' in cuerpo
        assert "document.getElementById(pestana.dataset.panel).hidden = !activa;" in cuerpo
        assert "htmx" not in cuerpo and "fetch" not in cuerpo


@pytest.mark.django_db
class TestElFormulario:
    def test_el_formulario(self, cliente, perez):
        """[CP-1267]"""
        respuesta = formulario(cliente)

        assert respuesta.status_code == 200
        crudo = respuesta.content.decode()
        assert "Modificar mis datos" in texto(respuesta)
        for nombre, valor, ayuda in (
            ("nombre_usuario", "Juan", "Ingrese su nombre"),
            ("apellido_usuario", "Pérez", "Ingrese su apellido"),
            ("telefono_usuario", "3874123456", "Ingrese su teléfono"),
            ("direccion_usuario", "Av. Belgrano 1250, Salta", "Calle, número y localidad"),
        ):
            etiqueta = campo(crudo, nombre)
            assert etiqueta, nombre
            etiqueta = html.unescape(etiqueta)
            assert f'value="{valor}"' in etiqueta, nombre
            assert f'placeholder="{ayuda}"' in etiqueta, nombre
        for nombre in ("dni_usuario", "correo_usuario", "password", "contrasena_usuario"):
            assert campo(crudo, nombre) is None, nombre
        for etiqueta in ("Nombre", "Apellido", "Teléfono", "Dirección"):
            assert etiqueta in texto(respuesta), etiqueta

        assert re.search(rf'<form\b[^>]*hx-post="{reverse(URL_CONFIRMAR)}"', crudo)
        assert re.search(r"<button\b[^>]*>\s*Confirmar", crudo)
        cancelar = re.search(r"<button\b([^>]*)>\s*Cancelar", crudo)
        assert cancelar
        assert f'hx-get="{reverse(URL_MI_CUENTA)}"' in cancelar.group(1)

        assert "Modificar datos" in texto(cliente.get(reverse(URL_MI_CUENTA)))
        assert datos_de(perez) == ANTES

    def test_los_datos_invalidos(self, cliente, perez, anuncios):
        """[CP-1268]"""
        respuesta = enviar(
            cliente,
            URL_CONFIRMAR,
            {
                "nombre_usuario": "Juan2",
                "apellido_usuario": "",
                "telefono_usuario": "387-412",
                "direccion_usuario": "A" * 101,
            },
        )

        crudo = html.unescape(respuesta.content.decode())
        errores = (
            "El nombre solo puede tener letras y espacios.",
            "El apellido es obligatorio.",
            TELEFONO_INVALIDO,
            "La dirección no puede superar los 100 caracteres.",
        )
        posiciones = []
        for nombre, error in zip(CAMPOS, errores):
            assert error in crudo, error
            posiciones += [crudo.index(f'name="{nombre}"'), crudo.index(error)]
        assert posiciones == sorted(posiciones), "cada error, debajo de su dato"
        assert PREGUNTA not in texto(respuesta)

        respuesta = enviar(cliente, URL_CONFIRMAR, {**NUEVOS, "nombre_usuario": "J" * 51})
        assert "El nombre no puede superar los 50 caracteres." in texto(respuesta)
        assert PREGUNTA not in texto(respuesta)

        respuesta = enviar(cliente, URL_CONFIRMAR, {**NUEVOS, "telefono_usuario": "1" * 21})
        cajas = re.findall(
            r'class="modal-error"[^>]*>(.*?)</div>', respuesta.content.decode(), re.DOTALL
        )
        assert [sin_etiquetas(caja) for caja in cajas] == [TELEFONO_INVALIDO]
        assert PREGUNTA not in texto(respuesta)

        assert datos_de(perez) == ANTES
        assert anuncios == []


@pytest.mark.django_db
class TestLaConfirmacion:
    def test_la_confirmacion(self, cliente, perez, anuncios):
        """[CP-1269]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, {**NUEVOS, "nombre_usuario": "  Juan Carlos  "})

        crudo = respuesta.content.decode()
        contenido = sin_etiquetas(crudo)
        assert PREGUNTA in contenido
        posiciones = [contenido.find(dato) for dato in LISTA_NUEVOS]
        assert -1 not in posiciones, posiciones
        assert posiciones == sorted(posiciones)
        assert re.search(rf'<form\b[^>]*hx-post="{reverse(URL_APLICAR)}"', crudo)
        assert re.search(r"<button\b[^>]*>\s*Aceptar", crudo)
        cancelar = re.search(r"<button\b([^>]*)>\s*Cancelar", crudo)
        assert cancelar
        assert f'hx-post="{reverse(URL_VOLVER)}"' in cancelar.group(1)
        ocultos = dict(
            re.findall(r'<input\b[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', crudo)
        )
        assert {nombre: html.unescape(ocultos.get(nombre, "")) for nombre in CAMPOS} == NUEVOS

        respuesta = enviar(cliente, URL_VOLVER, {**NUEVOS, "nombre_usuario": "  Juan Carlos  "})
        crudo = respuesta.content.decode()
        assert re.search(rf'<form\b[^>]*hx-post="{reverse(URL_CONFIRMAR)}"', crudo)
        for nombre, valor in NUEVOS.items():
            assert f'value="{valor}"' in html.unescape(campo(crudo, nombre) or ""), nombre

        assert datos_de(perez) == ANTES
        assert anuncios == []


@pytest.mark.django_db
class TestAceptar:
    def test_aceptar_modifica_los_datos(self, cliente, perez, anuncios):
        """[CP-1270]"""
        respuesta = enviar(cliente, URL_APLICAR, NUEVOS)

        assert recarga(respuesta)
        assert datos_de(perez) == {
            **ANTES,
            "nombre": "Juan Carlos",
            "telefono": "3874999888",
            "direccion": "San Martín 45",
        }
        assert Usuario.objects.get(pk=perez.pk).check_password(CONTRASENA)
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Modificación de usuario", "Juan Carlos Pérez", True)
        ]

        pantalla = cliente.get(reverse(URL_INVENTARIO)).content.decode()
        assert EXITO in sin_etiquetas(pantalla)
        boton = boton_de_mi_cuenta(pantalla)
        assert boton and "Juan Carlos Pérez" in boton[1]

    def test_los_datos_que_no_se_modifican(self, cliente, perez, gerente, anuncios):
        """[CP-1271]"""
        de_mas = {
            "dni_usuario": "40111222",
            "correo_usuario": "otro@gama.com",
            "password": "Nueva#2026",
            "contrasena_usuario": "Nueva#2026",
            "roles": [1],
            "estado": "Inactivo",
            "baja": "on",
        }

        respuesta = enviar(cliente, URL_CONFIRMAR, {**NUEVOS, **de_mas})
        crudo = respuesta.content.decode()
        assert PREGUNTA in sin_etiquetas(crudo)
        for valor in ("40111222", "otro@gama.com", "Nueva#2026", "Inactivo"):
            assert valor not in crudo, valor
        ocultos = set(re.findall(r'<input\b[^>]*type="hidden"[^>]*name="([^"]+)"', crudo))
        assert ocultos - {"csrfmiddlewaretoken"} == set(CAMPOS)
        enviar(cliente, URL_VOLVER, {**NUEVOS, **de_mas})
        assert recarga(enviar(cliente, URL_APLICAR, {**NUEVOS, **de_mas}))

        assert datos_de(perez) == {
            **ANTES,
            "nombre": "Juan Carlos",
            "telefono": "3874999888",
            "direccion": "San Martín 45",
        }
        assert Usuario.objects.get(pk=perez.pk).check_password(CONTRASENA)

        navegador_del_gerente = Client()
        navegador_del_gerente.force_login(gerente)
        assert recarga(
            enviar(
                navegador_del_gerente,
                URL_APLICAR,
                {
                    "nombre_usuario": "Ricardo Hernán",
                    "apellido_usuario": "Lovera",
                    "telefono_usuario": "3874000000",
                    "direccion_usuario": "Calle de Prueba 100, Salta",
                    "dni_usuario": "40111222",
                },
            )
        )
        guardado = Usuario.objects.get(pk=gerente.pk)
        assert (guardado.nombre_usuario, guardado.apellido_usuario, guardado.dni_usuario) == (
            "Ricardo Hernán",
            "Lovera",
            "11222333",
        )

    def test_los_datos_alterados_en_el_camino(self, cliente, perez, anuncios):
        """[CP-1272]"""
        for url in (URL_VOLVER, URL_APLICAR):
            respuesta = enviar(cliente, url, {**NUEVOS, "telefono_usuario": "abc"})
            assert TELEFONO_INVALIDO in texto(respuesta), url
            assert re.search(
                rf'<form\b[^>]*hx-post="{reverse(URL_CONFIRMAR)}"', respuesta.content.decode()
            ), url
            assert not recarga(respuesta), url

        assert datos_de(perez) == ANTES
        assert anuncios == []

    def test_el_mensaje_sin_pantallas_y_sin_acceso(self, client, perez, benitez, vendedor):
        """[CP-1273]"""
        client.force_login(benitez)
        datos = {
            "nombre_usuario": "Carlos",
            "apellido_usuario": "Benítez",
            "telefono_usuario": "3874555666",
            "direccion_usuario": "Calle de Prueba 100, Salta",
        }
        assert recarga(enviar(client, URL_APLICAR, datos))
        pantalla = texto(client.get(reverse(URL_SIN_ROL)))
        assert EXITO in pantalla
        assert pantalla.index(EXITO) < pantalla.index("Ups, parece que no posee ningún rol")

        perez.roles.set([vendedor])
        client.force_login(perez)
        assert recarga(enviar(client, URL_APLICAR, NUEVOS))
        pantalla = texto(client.get(reverse(URL_CLIENTES)))
        assert EXITO in pantalla
        assert pantalla.index(EXITO) < pantalla.index("No tiene acceso a")

    def test_la_falla_inesperada(self, cliente, perez, anuncios):
        """[CP-1274]"""
        with patch.object(Usuario, "modificar", side_effect=DatabaseError("la base no responde")):
            enviar(cliente, URL_APLICAR, NUEVOS)

        assert FALLA in texto(cliente.get(reverse(URL_INVENTARIO)))
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Modificación de usuario", False)
        ]
        assert datos_de(perez) == ANTES


@pytest.mark.django_db
class TestElAcceso:
    def pedidos(self, navegador):
        return (
            navegador.get(reverse(URL_MI_CUENTA)),
            navegador.get(reverse(URL_EDITAR)),
            navegador.post(reverse(URL_CONFIRMAR), NUEVOS),
            navegador.post(reverse(URL_VOLVER), NUEVOS),
            navegador.post(reverse(URL_APLICAR), NUEVOS),
        )

    def test_sin_sesion_o_con_la_cuenta_dada_de_baja(self, client, perez, gerente, anuncios):
        """[CP-1275]"""
        for respuesta in self.pedidos(client):
            assert respuesta.status_code == 302
            assert respuesta.url.startswith(reverse(URL_LOGIN))

        navegador_de_juan = Client()
        navegador_de_juan.force_login(perez)
        navegador_del_gerente = Client()
        navegador_del_gerente.force_login(gerente)
        assert recarga(
            navegador_del_gerente.post(
                reverse(URL_APLICAR_BAJA, args=[perez.pk]),
                {"password": CONTRASENA},
                HTTP_HX_REQUEST="true",
            )
        )
        anuncios.clear()

        for respuesta in self.pedidos(navegador_de_juan):
            assert respuesta.status_code == 302
            assert respuesta.url.startswith(reverse(URL_LOGIN))

        assert datos_de(perez) == {**ANTES, "estado": "Inactivo", "baja": True}
        assert anuncios == []
