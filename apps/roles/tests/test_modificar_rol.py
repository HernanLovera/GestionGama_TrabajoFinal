"""
Pruebas de la modificación de un rol (paso 4 del módulo de roles) — Gestión
Gama.

Pruebas de integración: piden la ventana de la modificación y sus pasos con el
cliente de pruebas de Django, como lo hace HTMX, y verifican lo que recibe el
gerente, el rol modificado y el anuncio. Una prueba verifica, además, que
quitarle un permiso a un rol corte una operación que un usuario con ese rol
estaba haciendo.

Fuentes: CU-71, CO-77, CO-78, RF-21 y las decisiones del autor D-622 a D-629
(docs/Roles/pruebas/PRUEBAS_roles_modelos.md y PRUEBAS_roles_pantallas.md), con
D-547, D-573, D-574 y D-614 a D-621.

Del código existente se toman solo los nombres de las URL de la pantalla de
roles y del alta de un producto, la señal de los anuncios, los modelos de roles
y de inventario y el ayudante de los usuarios. Los nombres nuevos son los
aprobados: las direcciones roles:editar_rol, roles:confirmar_editar_rol,
roles:volver_editar_rol y roles:aplicar_editar_rol, con el id del rol.
"""

import html
import re
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import Categoria, FormulaCalculo, Marca, Modelo, Producto, Tamano
from apps.roles.forms import RolAltaForm
from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

URL_ROLES = "roles:roles"
URL_EDITAR = "roles:editar_rol"
URL_CONFIRMAR = "roles:confirmar_editar_rol"  # Aceptar de la ventana
URL_VOLVER = "roles:volver_editar_rol"  # Cancelar de la confirmación
URL_APLICAR = "roles:aplicar_editar_rol"  # Aceptar de la confirmación
URL_ALTA_PRODUCTO = "inventario:agregar_producto"
URL_ACEPTAR_ALTA_PRODUCTO = "inventario:confirmar_agregar"

PREGUNTA = '¿Está seguro de que quiere modificar el rol "{}"?'
SIN_ACCESO = "No tiene acceso a los roles."
REPETIDO = "Ya existe un rol con ese nombre."
SIN_PERMISOS = "El rol debe tener al menos un permiso."
GERENTE = "El rol de gerente no se puede modificar."
DADO_DE_BAJA = "No se puede modificar: el rol está dado de baja."
NO_EXISTE = "El rol no existe."
ALTA_DE_PRODUCTOS = "Permite ingresar un nuevo producto al inventario."


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    return html.unescape(respuesta.content.decode())


def permiso(nombre):
    return Permiso.objects.get(nombre=nombre)


def datos(nombre="Vendedor", descripcion="Atiende el mostrador.", permisos=None):
    if permisos is None:
        permisos = [
            permiso("ventas.ver_ventas"),
            permiso("ventas.registrar_venta"),
            permiso("ventas.anular_venta"),
        ]
    return {"nombre_rol": nombre, "descripcion": descripcion, "permisos": [p.pk for p in permisos]}


def los_de(rol):
    """Los datos actuales del rol, como los carga la ventana."""
    return datos(rol.nombre_rol, rol.descripcion, list(rol.permisos.all()))


def enviar(client, url, rol_pk, valores):
    return client.post(reverse(url, args=[rol_pk]), valores, HTTP_HX_REQUEST="true")


def ventana(client, rol_pk):
    return client.get(reverse(URL_EDITAR, args=[rol_pk]), HTTP_HX_REQUEST="true")


def aceptar(client, rol_pk, valores):
    """Presiona Aceptar en la ventana de la modificación."""
    return enviar(client, URL_CONFIRMAR, rol_pk, valores)


def pide_confirmacion(respuesta, nombre="Cajero"):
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
    ids = set()
    for casilla in re.findall(r'<input\b[^>]*name="permisos"[^>]*>', respuesta.content.decode()):
        if re.search(r"\bchecked\b", casilla):
            ids.add(int(re.search(r'value="(\d+)"', casilla).group(1)))
    return ids


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def estado(rol):
    rol = Rol.objects.get(pk=rol.pk)
    return (rol.nombre_rol, rol.descripcion, rol.baja, {p.nombre for p in rol.permisos.all()})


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
def cajero(db):
    return Rol.crear(
        "Cajero",
        "Registra y cobra ventas.",
        [permiso("ventas.ver_ventas"), permiso("ventas.registrar_venta")],
    )


@pytest.fixture
def repositor(db):
    rol = Rol.crear("Repositor", "Repone la mercadería.", [permiso("ventas.ver_ventas")])
    Rol.objects.filter(pk=rol.pk).update(baja=True)
    return Rol.objects.get(pk=rol.pk)


@pytest.fixture
def cliente(client, cajero, repositor):
    """El navegador con la sesión del gerente."""
    client.force_login(crear_usuario(roles=Rol.objects.filter(pk=1)))
    return client


# ############################################################################
# 6. LA MODIFICACIÓN DE UN ROL
# ############################################################################


@pytest.mark.django_db
class TestLaVentana:
    def test_la_ventana_de_la_modificacion(self, cliente, cajero):
        """[CP-1207]"""
        pantalla = cliente.get(reverse(URL_ROLES)).content.decode()
        editar = reverse(URL_EDITAR, args=[cajero.pk])
        botones = re.findall(r"<button\b[^>]*>", pantalla)
        assert any(
            'aria-label="Modificar rol"' in boton and f'hx-get="{editar}"' in boton
            for boton in botones
        )

        respuesta = ventana(cliente, cajero.pk)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert "Modificar rol" in contenido
        assert "Crear rol" not in contenido
        confirmar = reverse(URL_CONFIRMAR, args=[cajero.pk])
        assert re.search(rf'<form\b[^>]*hx-post="{confirmar}"', contenido)
        assert 'value="Cajero"' in contenido
        assert "Registra y cobra ventas." in contenido
        assert (
            len(re.findall(r'<input\b[^>]*name="permisos"', contenido)) == Permiso.objects.count()
        )
        assert marcados(respuesta) == {p.pk for p in cajero.permisos.all()}


@pytest.mark.django_db
class TestAceptarControlaLosDatos:
    def test_aceptar_pide_la_confirmacion(self, cliente, cajero, anuncios):
        """[CP-1208]"""
        antes = estado(cajero)

        for valores in (datos(), los_de(cajero), {**los_de(cajero), "nombre_rol": "CAJERO"}):
            respuesta = aceptar(cliente, cajero.pk, valores)
            assert pide_confirmacion(respuesta), valores["nombre_rol"]
            assert "Aceptar" in texto(respuesta)
            assert "Cancelar" in texto(respuesta)

        assert estado(cajero) == antes
        assert anuncios == []

    def test_los_datos_invalidos(self, cliente, cajero):
        """[CP-1209]"""
        antes = estado(cajero)

        vacios = aceptar(cliente, cajero.pk, datos(nombre="", descripcion="", permisos=[]))
        assert not pide_confirmacion(vacios)
        for mensaje in (
            "El nombre es obligatorio.",
            "La descripción es obligatoria.",
            SIN_PERMISOS,
        ):
            assert mensaje in texto(vacios), mensaje

        valores = datos(nombre="empleado")
        repetido = aceptar(cliente, cajero.pk, valores)
        assert REPETIDO in texto(repetido)
        assert 'value="empleado"' in texto(repetido)
        assert "Atiende el mostrador." in texto(repetido)
        assert marcados(repetido) == set(valores["permisos"])

        assert estado(cajero) == antes

    def test_cancelar_de_la_confirmacion(self, cliente, cajero):
        """[CP-1210]"""
        antes = estado(cajero)
        valores = datos()
        confirmacion = aceptar(cliente, cajero.pk, valores)
        volver = re.escape(reverse(URL_VOLVER, args=[cajero.pk]))
        assert re.search(
            rf'<button\b[^>]*(hx-post|formaction)="{volver}"[^>]*>\s*Cancelar',
            confirmacion.content.decode(),
        )

        respuesta = enviar(cliente, URL_VOLVER, cajero.pk, copia(confirmacion))

        contenido = texto(respuesta)
        assert "Modificar rol" in contenido
        assert 'value="Vendedor"' in contenido
        assert "Atiende el mostrador." in contenido
        assert marcados(respuesta) == set(valores["permisos"])
        assert estado(cajero) == antes


@pytest.mark.django_db
class TestAceptarModificaElRol:
    def test_aceptar_modifica_el_rol(self, cliente, cajero, anuncios):
        """[CP-1211]"""
        valores = datos(permisos=[permiso("inventario.ver_inventario")])
        respuesta = enviar(
            cliente, URL_APLICAR, cajero.pk, copia(aceptar(cliente, cajero.pk, valores))
        )

        assert recarga(respuesta)
        assert estado(cajero) == (
            "Vendedor",
            "Atiende el mostrador.",
            False,
            {"inventario.ver_inventario"},
        )
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Modificación de rol", "Vendedor", True)
        ]

        pantalla = cliente.get(reverse(URL_ROLES))
        assert 'Rol "Vendedor" modificado con éxito.' in texto(pantalla)
        nombres = [rol.nombre_rol for rol in pantalla.context["roles"]]
        assert "Vendedor" in nombres
        assert "Cajero" not in nombres

    def test_aceptar_vuelve_a_controlar(self, cliente, cajero, anuncios):
        """[CP-1212]"""
        antes = estado(cajero)
        enviada = copia(aceptar(cliente, cajero.pk, datos()))
        Rol.crear("Vendedor", "Otro.", [permiso("ventas.ver_ventas")])

        repetido = enviar(cliente, URL_APLICAR, cajero.pk, enviada)
        assert REPETIDO in texto(repetido)
        assert not recarga(repetido)

        sin_permisos = {**enviada, "nombre_rol": ["Encargado"]}
        sin_permisos.pop("permisos")
        respuesta = enviar(cliente, URL_APLICAR, cajero.pk, sin_permisos)
        assert SIN_PERMISOS in texto(respuesta)

        otra = copia(aceptar(cliente, cajero.pk, datos(nombre="Encargado")))
        Rol.objects.filter(pk=cajero.pk).update(baja=True)
        dado_de_baja = enviar(cliente, URL_APLICAR, cajero.pk, otra)
        assert DADO_DE_BAJA in texto(dado_de_baja)

        assert estado(cajero)[:2] == antes[:2]
        assert estado(cajero)[3] == antes[3]
        assert anuncios == []

    def test_la_falla_inesperada(self, cliente, cajero, anuncios):
        """[CP-1213]"""
        antes = estado(cajero)
        enviada = copia(aceptar(cliente, cajero.pk, datos()))

        with patch.object(Rol, "modificar", side_effect=RuntimeError("La base no responde")):
            enviar(cliente, URL_APLICAR, cajero.pk, enviada)

        assert "No se pudo modificar el rol." in texto(cliente.get(reverse(URL_ROLES)))
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [("Modificación de rol", False)]
        assert estado(cajero) == antes


@pytest.mark.django_db
class TestRolesQueNoSeModifican:
    @pytest.mark.parametrize(
        "cual, mensaje",
        [("gerente", GERENTE), ("repositor", DADO_DE_BAJA), ("ninguno", NO_EXISTE)],
    )
    def test_los_roles_que_no_se_modifican(self, cliente, repositor, anuncios, cual, mensaje):
        """[CP-1214]"""
        rol_pk = {"gerente": 1, "repositor": repositor.pk, "ninguno": 999999}[cual]
        antes = [estado(rol) for rol in Rol.objects.all()]

        respuestas = [
            ventana(cliente, rol_pk),
            aceptar(cliente, rol_pk, datos()),
            enviar(cliente, URL_VOLVER, rol_pk, datos()),
            enviar(cliente, URL_APLICAR, rol_pk, datos()),
        ]

        for respuesta in respuestas:
            assert mensaje in texto(respuesta)
        assert [estado(rol) for rol in Rol.objects.all()] == antes
        assert anuncios == []

    def test_solo_el_gerente(self, client, cajero, anuncios):
        """[CP-1215]"""
        client.force_login(crear_usuario(roles=Rol.objects.filter(pk=2)))
        antes = estado(cajero)

        respuestas = [
            ventana(client, cajero.pk),
            aceptar(client, cajero.pk, datos()),
            enviar(client, URL_VOLVER, cajero.pk, datos()),
            enviar(client, URL_APLICAR, cajero.pk, datos()),
        ]

        for respuesta in respuestas:
            assert SIN_ACCESO in texto(respuesta)
        assert estado(cajero) == antes
        assert anuncios == []

    def test_el_rol_empleado_se_modifica(self, cliente):
        """[CP-1216]"""
        valores = datos(permisos=[permiso("ventas.ver_ventas")])
        confirmacion = aceptar(cliente, 2, valores)
        assert pide_confirmacion(confirmacion, "Empleado")

        assert recarga(enviar(cliente, URL_APLICAR, 2, copia(confirmacion)))

        empleado = Rol.objects.get(pk=2)
        assert empleado.nombre_rol == "Vendedor"
        assert {p.nombre for p in empleado.permisos.all()} == {"ventas.ver_ventas"}


@pytest.mark.django_db
class TestQuitarUnPermisoEnCurso:
    def test_quitar_un_permiso_corta_una_operacion_en_curso(self, cliente):
        """[CP-1217]"""
        FormulaCalculo.obtener_formula()
        producto = {
            "nombre": "Caja de tornillos 6x40",
            "cod_producto": "TOR001",
            "marca": Marca.objects.create(nombre="Bahco").pk,
            "modelo": Modelo.objects.create(nombre="B640").pk,
            "categoria": Categoria.objects.create(nombre="Fijaciones").pk,
            "tamano": Tamano.objects.create(nombre="6x40 mm").pk,
            "tipo_medicion": "Unidades",
            "precio_compra": "1000.00",
            "cant_paquete": "100",
            "cant_reposicion": "20",
            "cant_stock": "40",
            "umbral_minimo": "10",
        }
        empleado = Client()
        empleado.force_login(crear_usuario(roles=Rol.objects.filter(pk=2)))

        abierta = empleado.get(reverse(URL_ALTA_PRODUCTO), HTTP_HX_REQUEST="true")
        assert abierta.status_code == 200
        assert "no tiene acceso" not in texto(abierta).lower()

        rol = Rol.objects.get(pk=2)
        sin_alta = [p for p in rol.permisos.all() if p.descripcion != ALTA_DE_PRODUCTOS]
        assert len(sin_alta) == rol.permisos.count() - 1
        confirmacion = aceptar(cliente, 2, datos(rol.nombre_rol, rol.descripcion, sin_alta))
        assert recarga(enviar(cliente, URL_APLICAR, 2, copia(confirmacion)))

        respuesta = empleado.post(
            reverse(URL_ACEPTAR_ALTA_PRODUCTO), producto, HTTP_HX_REQUEST="true"
        )

        assert "no tiene acceso" in texto(respuesta).lower()
        assert not Producto.objects.exists()


# ############################################################################
# 9. MARCAR LOS PERMISOS DE UN MÓDULO — D-709
# ############################################################################


@pytest.mark.django_db
class TestLaCasillaDeCadaModulo:
    def test_la_casilla_de_cada_modulo_en_la_modificacion(self, cliente, cajero):
        """[CP-1313] Paso 2."""
        respuesta = ventana(cliente, cajero.pk)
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
        assert marcados(respuesta) == {p.pk for p in cajero.permisos.all()}


# ############################################################################
# 10. CAJA BLANCA DE LAS OPERACIONES — D-927
# ############################################################################


@pytest.mark.django_db
class TestCajaBlancaModificacion:
    @pytest.mark.parametrize(
        "nombre, cambio, mensaje",
        [
            ("Vendedor", "nombre", REPETIDO),
            ("Encargado", "baja", DADO_DE_BAJA),
        ],
        ids=["otro_tomo_el_nombre", "se_dio_de_baja"],
    )
    def test_al_modificar_algo_cambio(self, cliente, cajero, anuncios, nombre, cambio, mensaje):
        """[CP-1658]"""
        antes = estado(cajero)
        confirmacion = aceptar(
            cliente, cajero.pk, datos(nombre=nombre, permisos=list(cajero.permisos.all()))
        )
        assert pide_confirmacion(confirmacion)
        original = RolAltaForm.is_valid
        controles = []

        def con_un_cambio_despues(form):
            """Otro cambia el rol, o toma su nombre, justo después del primer control."""
            valido = original(form)
            if not controles:
                controles.append(valido)
                if cambio == "nombre":
                    Rol.crear("Vendedor", "Otro.", [permiso("ventas.ver_ventas")])
                else:
                    Rol.objects.get(pk=cajero.pk).dar_baja()
            return valido

        with patch.object(
            RolAltaForm, "is_valid", autospec=True, side_effect=con_un_cambio_despues
        ):
            respuesta = enviar(cliente, URL_APLICAR, cajero.pk, copia(confirmacion))

        assert not recarga(respuesta)
        assert mensaje in texto(respuesta)
        assert estado(cajero)[:2] == antes[:2]
        assert estado(cajero)[3] == antes[3]
        assert anuncios == []
