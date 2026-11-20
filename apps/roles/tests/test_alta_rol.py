"""
Pruebas del alta de un rol (paso 3 del módulo de roles) — Gestión Gama.

Pruebas de integración: piden la ventana del alta y sus pasos con el cliente de
pruebas de Django, como lo hace HTMX, y verifican lo que recibe el gerente, el
rol registrado y el anuncio.

Fuentes: CU-70, CO-74 a CO-76, RF-20, RF-21 y las decisiones del autor D-614 a
D-621 (docs/Roles/pruebas/PRUEBAS_roles_pantallas.md), con D-541, D-542, D-547
y D-80/D-538 (los permisos se llaman "módulo.acción").

Del código existente se toman solo el nombre de la URL de la pantalla de
roles, la señal de los anuncios, el modelo de roles y el ayudante de los
usuarios. Los nombres nuevos son los aprobados: las direcciones
roles:agregar_rol, roles:confirmar_agregar_rol, roles:volver_agregar_rol y
roles:aplicar_agregar_rol, y los campos nombre_rol, descripcion y permisos.

"Orden alfabético" se toma sin distinguir mayúsculas ni tildes.
"""

import html
import re
import unicodedata
from unittest.mock import patch

import pytest
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.forms import RolAltaForm
from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

URL_ROLES = "roles:roles"
URL_AGREGAR = "roles:agregar_rol"
URL_CONFIRMAR = "roles:confirmar_agregar_rol"  # Aceptar de la ventana
URL_VOLVER = "roles:volver_agregar_rol"  # Cancelar de la confirmación
URL_APLICAR = "roles:aplicar_agregar_rol"  # Aceptar de la confirmación

PREGUNTA = '¿Está seguro de que quiere dar de alta el rol "{}"?'
SIN_ACCESO = "No tiene acceso a los roles."
REPETIDO = "Ya existe un rol con ese nombre."
SIN_PERMISOS = "El rol debe tener al menos un permiso."
DESCRIPCION = "Controla el local."


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    return html.unescape(respuesta.content.decode())


def dos_permisos():
    return list(
        Permiso.objects.filter(nombre__in=["ventas.ver_ventas", "inventario.ver_inventario"])
    )


def datos(nombre="Supervisor", descripcion=DESCRIPCION, permisos=None):
    if permisos is None:
        permisos = dos_permisos()
    return {"nombre_rol": nombre, "descripcion": descripcion, "permisos": [p.pk for p in permisos]}


def enviar(client, url, valores):
    return client.post(reverse(url), valores, HTTP_HX_REQUEST="true")


def aceptar(client, valores):
    """Presiona Aceptar en la ventana del alta."""
    return enviar(client, URL_CONFIRMAR, valores)


def pide_confirmacion(respuesta, nombre="Supervisor"):
    return PREGUNTA.format(nombre) in texto(respuesta)


def copia(confirmacion):
    """La copia oculta de los datos que lleva la confirmación, como la envía."""
    valores = {}
    for campo in re.findall(r'<input\b[^>]*type="hidden"[^>]*>', confirmacion.content.decode()):
        nombre = re.search(r'name="([^"]*)"', campo).group(1)
        valor = re.search(r'value="([^"]*)"', campo)
        valores.setdefault(nombre, []).append(html.unescape(valor.group(1)) if valor else "")
    return valores


def marcados(respuesta):
    """Los id de los permisos marcados en la ventana."""
    ids = set()
    for casilla in re.findall(r'<input\b[^>]*name="permisos"[^>]*>', respuesta.content.decode()):
        if re.search(r"\bchecked\b", casilla):
            ids.add(int(re.search(r'value="(\d+)"', casilla).group(1)))
    return ids


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def alfabetico(cadena):
    """La clave del orden alfabético: sin distinguir mayúsculas ni tildes."""
    sin_tildes = unicodedata.normalize("NFKD", cadena)
    return "".join(c for c in sin_tildes if not unicodedata.combining(c)).casefold()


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
def roles(db):
    """Cajero (activo) y Repositor (dado de baja), además de Gerente y Empleado."""
    permiso = [Permiso.objects.get(nombre="ventas.ver_ventas")]
    Rol.crear("Cajero", "Registra y cobra ventas.", permiso)
    repositor = Rol.crear("Repositor", "Repone la mercadería.", permiso)
    Rol.objects.filter(pk=repositor.pk).update(baja=True)


@pytest.fixture
def cliente(client, roles):
    """El navegador con la sesión del gerente."""
    client.force_login(crear_usuario(roles=Rol.objects.filter(pk=1)))
    return client


# ############################################################################
# 5. EL ALTA DE UN ROL
# ############################################################################


@pytest.mark.django_db
class TestLaVentana:
    def test_la_ventana_del_alta(self, cliente):
        """[CP-1193]"""
        pantalla = cliente.get(reverse(URL_ROLES)).content.decode()
        agregar = re.escape(reverse(URL_AGREGAR))
        assert re.search(
            rf'<button\b[^>]*hx-get="{agregar}"[^>]*>(?:(?!</button>).)*Agregar rol', pantalla, re.S
        )

        respuesta = cliente.get(reverse(URL_AGREGAR), HTTP_HX_REQUEST="true")

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        for parte in ("Crear rol", "Nombre del rol", "Descripción", "Permisos", "Aceptar"):
            assert parte in contenido, parte
        assert re.search(r'<button\b[^>]*type="button"[^>]*>\s*Cancelar', contenido)

        permisos = list(Permiso.objects.all())
        casillas = re.findall(r'<input\b[^>]*name="permisos"[^>]*>', contenido)
        assert len(casillas) == len(permisos)
        for permiso in permisos:
            assert permiso.nombre not in contenido, permiso.nombre

        # Los módulos y, dentro de cada uno, los permisos, en orden alfabético.
        modulos = {}
        for permiso in permisos:
            modulos.setdefault(permiso.nombre.split(".")[0], []).append(permiso.descripcion)
        assert sorted(modulos) == [
            "clientes",
            "descuentos",
            "inventario",
            "pedidos",
            "proveedores",
            "ventas",
        ]
        posicion = 0
        for modulo in sorted(modulos):
            titulo = re.compile(rf">\s*{modulo.capitalize()}\s*<")
            encontrado = titulo.search(contenido, posicion)
            assert encontrado is not None, modulo
            posicion = encontrado.end()
            for descripcion in sorted(modulos[modulo], key=alfabetico):
                lugar = contenido.find(descripcion, posicion)
                assert lugar != -1, descripcion
                posicion = lugar + len(descripcion)


@pytest.mark.django_db
class TestAceptarControlaLosDatos:
    def test_con_datos_validos_pide_la_confirmacion(self, cliente, anuncios):
        """[CP-1194]"""
        respuesta = aceptar(cliente, datos())

        assert pide_confirmacion(respuesta)
        assert "Aceptar" in texto(respuesta)
        assert "Cancelar" in texto(respuesta)
        assert not Rol.objects.filter(nombre_rol="Supervisor").exists()
        assert anuncios == []

    def test_datos_obligatorios(self, cliente):
        """[CP-1195]"""
        vacios = aceptar(cliente, datos(nombre="", descripcion="", permisos=[]))
        assert not pide_confirmacion(vacios, "")
        for mensaje in (
            "El nombre es obligatorio.",
            "La descripción es obligatoria.",
            SIN_PERMISOS,
        ):
            assert mensaje in texto(vacios), mensaje

        espacios = aceptar(cliente, datos(nombre="   ", descripcion="   "))
        assert "El nombre es obligatorio." in texto(espacios)
        assert "La descripción es obligatoria." in texto(espacios)
        assert SIN_PERMISOS not in texto(espacios)

        assert Rol.objects.count() == 4

    def test_los_largos(self, cliente):
        """[CP-1196]"""
        largos = aceptar(cliente, datos(nombre="A" * 51, descripcion="B" * 501))
        assert "El nombre no puede superar los 50 caracteres." in texto(largos)
        assert "La descripción no puede superar los 500 caracteres." in texto(largos)

        assert pide_confirmacion(
            aceptar(cliente, datos(nombre="A" * 50, descripcion="B" * 500)), "A" * 50
        )

    def test_el_nombre_repetido(self, cliente):
        """[CP-1197]"""
        for nombre in ("cajero", " GERENTE "):
            respuesta = aceptar(cliente, datos(nombre=nombre))
            assert REPETIDO in texto(respuesta), nombre
            assert not pide_confirmacion(respuesta, nombre.strip())

        assert pide_confirmacion(aceptar(cliente, datos(nombre="Repositor")), "Repositor")

    def test_lo_cargado_se_conserva(self, cliente):
        """[CP-1198]"""
        permisos = dos_permisos()
        respuesta = aceptar(cliente, datos(nombre="Cajero", permisos=permisos))

        contenido = texto(respuesta)
        assert REPETIDO in contenido
        assert 'value="Cajero"' in contenido
        assert DESCRIPCION in contenido
        assert marcados(respuesta) == {p.pk for p in permisos}

    def test_cancelar_de_la_confirmacion(self, cliente):
        """[CP-1199]"""
        permisos = dos_permisos()
        confirmacion = aceptar(cliente, datos(permisos=permisos))
        volver = re.escape(reverse(URL_VOLVER))
        assert re.search(
            rf'<button\b[^>]*(hx-post|formaction)="{volver}"[^>]*>\s*Cancelar',
            confirmacion.content.decode(),
        )

        respuesta = enviar(cliente, URL_VOLVER, copia(confirmacion))

        contenido = texto(respuesta)
        assert "Crear rol" in contenido
        assert 'value="Supervisor"' in contenido
        assert DESCRIPCION in contenido
        assert marcados(respuesta) == {p.pk for p in permisos}
        assert not Rol.objects.filter(nombre_rol="Supervisor").exists()


@pytest.mark.django_db
class TestAceptarRegistraElRol:
    def test_aceptar_registra_el_rol(self, cliente, anuncios):
        """[CP-1200]"""
        permisos = dos_permisos()
        confirmacion = aceptar(cliente, datos(nombre="  Supervisor  ", permisos=permisos))

        respuesta = enviar(cliente, URL_APLICAR, copia(confirmacion))

        assert recarga(respuesta)
        rol = Rol.objects.get(nombre_rol="Supervisor")
        assert rol.baja is False
        assert rol.descripcion == DESCRIPCION
        assert set(rol.permisos.all()) == set(permisos)
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Alta de rol", "Supervisor", True)
        ]

        pantalla = cliente.get(reverse(URL_ROLES))
        assert 'Rol "Supervisor" registrado con éxito.' in texto(pantalla)
        assert "Supervisor" in [r.nombre_rol for r in pantalla.context["roles"]]

    def test_aceptar_vuelve_a_controlar(self, cliente, anuncios):
        """[CP-1201]"""
        enviada = copia(aceptar(cliente, datos()))
        Rol.crear("Supervisor", "Otro.", dos_permisos())

        repetido = enviar(cliente, URL_APLICAR, enviada)
        assert REPETIDO in texto(repetido)
        assert not recarga(repetido)
        assert Rol.objects.filter(nombre_rol="Supervisor").count() == 1

        sin_permisos = {**enviada, "nombre_rol": ["Encargado"]}
        sin_permisos.pop("permisos")
        respuesta = enviar(cliente, URL_APLICAR, sin_permisos)
        assert SIN_PERMISOS in texto(respuesta)
        assert not Rol.objects.filter(nombre_rol="Encargado").exists()

        assert anuncios == []

    def test_la_falla_inesperada(self, cliente, anuncios):
        """[CP-1202]"""
        enviada = copia(aceptar(cliente, datos()))

        with patch.object(Rol, "crear", side_effect=RuntimeError("La base no responde")):
            enviar(cliente, URL_APLICAR, enviada)

        assert "No se pudo registrar el rol." in texto(cliente.get(reverse(URL_ROLES)))
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [("Alta de rol", False)]
        assert not Rol.objects.filter(nombre_rol="Supervisor").exists()


@pytest.mark.django_db
class TestAcceso:
    def test_solo_el_gerente(self, client, roles, anuncios):
        """[CP-1203]"""
        client.force_login(crear_usuario(roles=Rol.objects.filter(pk=2)))

        respuestas = [
            client.get(reverse(URL_AGREGAR), HTTP_HX_REQUEST="true"),
            enviar(client, URL_CONFIRMAR, datos()),
            enviar(client, URL_VOLVER, datos()),
            enviar(client, URL_APLICAR, datos()),
        ]

        for respuesta in respuestas:
            assert SIN_ACCESO in texto(respuesta)
        assert not Rol.objects.filter(nombre_rol="Supervisor").exists()
        assert anuncios == []


# ############################################################################
# 9. MARCAR LOS PERMISOS DE UN MÓDULO — D-709
# ############################################################################


@pytest.mark.django_db
class TestLaCasillaDeCadaModulo:
    def test_la_casilla_de_cada_modulo_en_el_alta(self, cliente):
        """[CP-1313] Paso 1."""
        respuesta = cliente.get(reverse(URL_AGREGAR), HTTP_HX_REQUEST="true")
        contenido = respuesta.content.decode()

        filas = re.findall(r'<tr\b[^>]*class="fila-modulo"[^>]*>(.*?)</tr>', contenido, re.S)
        assert len(filas) == 6
        for modulo, fila in zip(
            ["Clientes", "Descuentos", "Inventario", "Pedidos", "Proveedores", "Ventas"], filas
        ):
            etiqueta = re.search(
                rf'<label\b[^>]*for="modulo-{modulo.lower()}"[^>]*>\s*{modulo}\s*</label>', fila
            )
            casilla = re.search(r'<input\b[^>]*type="checkbox"[^>]*>', fila)
            assert etiqueta and casilla and etiqueta.start() < casilla.start(), modulo
            atributos = casilla.group(0)
            for atributo in (
                'class="casilla-modulo"',
                f'id="modulo-{modulo.lower()}"',
                f'data-modulo="{modulo}"',
                'onchange="marcarModulo(this)"',
            ):
                assert atributo in atributos, (modulo, atributo)
            assert not re.search(r"\bname=|\bchecked\b", atributos), modulo

        for permiso in Permiso.objects.all():
            modulo = permiso.nombre.split(".")[0].capitalize()
            casilla = re.search(rf'<input\b[^>]*id="permiso-{permiso.pk}"[^>]*>', contenido).group(
                0
            )
            assert f'data-modulo="{modulo}"' in casilla, permiso.nombre
            assert f"onchange=\"actualizarModulo('{modulo}')\"" in casilla, permiso.nombre
        assert "function marcarModulo(" in contenido
        assert "function actualizarModulo(" in contenido
        casillas = re.findall(r'<input\b[^>]*name="permisos"[^>]*>', contenido)
        assert len(casillas) == Permiso.objects.count()
        assert marcados(respuesta) == set()


# ############################################################################
# 10. CAJA BLANCA DE LAS OPERACIONES — D-927
# ############################################################################


@pytest.mark.django_db
class TestCajaBlancaAlta:
    def test_al_registrar_otro_registro_el_mismo_nombre(self, cliente, anuncios):
        """[CP-1657]"""
        confirmacion = aceptar(cliente, datos())
        assert pide_confirmacion(confirmacion)
        original = RolAltaForm.is_valid
        controles = []

        def con_otro_alta_despues(form):
            """Otro registra un rol con el mismo nombre justo después del primer control."""
            valido = original(form)
            if not controles:
                controles.append(valido)
                Rol.crear("Supervisor", "Otro.", dos_permisos())
            return valido

        with patch.object(
            RolAltaForm, "is_valid", autospec=True, side_effect=con_otro_alta_despues
        ):
            respuesta = enviar(cliente, URL_APLICAR, copia(confirmacion))

        assert not recarga(respuesta)
        assert REPETIDO in texto(respuesta)
        assert list(
            Rol.objects.filter(nombre_rol="Supervisor").values_list("descripcion", flat=True)
        ) == ["Otro."]
        assert anuncios == []
