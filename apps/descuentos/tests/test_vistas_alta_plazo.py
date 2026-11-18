"""
Pruebas de la pantalla de alta de descuento por plazo (CU-87) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-87, su DSS, los contratos CO-95 a CO-97, sus DSD, RNF-04, RNF-10,
RF-20, RF-21 y las decisiones del autor D-148, D-149, D-151, D-153 y D-190 a D-195.

Del código existente se toman solo los nombres de las URL (agregar_plazo,
confirmar_plazo, volver_plazo, aplicar_plazo, buscar_producto_plazo), el del
parámetro de la búsqueda (busqueda) y el dato "form" que la pantalla entrega a la
plantilla. La URL para seleccionar un producto (seleccionar_producto_plazo) y los
nombres de los campos (los del modelo, fecha_inicio, fecha_finalizacion y
productos) son los acordados (D-195).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "está seguro"           la confirmación del alta
  "éxito"                 el alta se realizó (CU-87 paso 8)
  "no tiene acceso"       falta el permiso de alta
  "no se pudo"            falla inesperada
  "no existe"             el producto elegido no existe o está dado de baja
  "ya está en la lista"   el producto elegido ya se agregó
  "al menos un producto"  no se agregó ningún producto (CU-87 excepción 6)
El nombre del descuento aparece entre comillas en esos mensajes (en el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso de alta se quita ese permiso de la
    respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

import html
import re
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core import mail
from django.db import DatabaseError
from django.urls import reverse
from freezegun import freeze_time

from apps.clientes.models import Cliente
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorPlazo, Descuento
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_FORMULARIO = "descuentos:agregar_plazo"
URL_BUSCAR = "descuentos:buscar_producto_plazo"
URL_SELECCIONAR = "descuentos:seleccionar_producto_plazo"
URL_GUARDAR = "descuentos:confirmar_plazo"  # "Guardar": pide la confirmación
URL_CANCELAR = "descuentos:volver_plazo"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "descuentos:aplicar_plazo"  # "Confirmar": registra
URL_DESCUENTOS = "descuentos:descuentos"

CAMPOS = {"nombre_desc", "porcentaje_desc", "fecha_inicio", "fecha_finalizacion", "productos"}


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def enviar(cliente, url, datos):
    """Envía el formulario desde la pantalla (pedido de HTMX, sin recargar)."""
    return cliente.post(reverse(url), datos, HTTP_HX_REQUEST="true")


def buscar(cliente, texto):
    return cliente.get(reverse(URL_BUSCAR), {"busqueda": texto}, HTTP_HX_REQUEST="true")


def seleccionar(cliente, codigo, en_la_lista=()):
    """Elige un producto por su código, con la lista que ya tenía la pantalla."""
    datos = {"cod_producto": codigo, "productos": [p.pk for p in en_la_lista]}
    return enviar(cliente, URL_SELECCIONAR, datos)


def lista(respuesta):
    """Los productos de la lista que muestra la pantalla (los que se enviarán al guardar)."""
    ids = re.findall(r'name="productos"[^>]*value="(\d+)"', respuesta.content.decode())
    return [int(pk) for pk in ids]


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


def formulario(elegidos, **cambios):
    """Los datos del alta, con los productos elegidos, como los envía el navegador."""
    datos = {
        "nombre_desc": "Verano",
        "porcentaje_desc": "20",
        "fecha_inicio": "01/01",
        "fecha_finalizacion": "31/03",
        "productos": [p.pk for p in elegidos],
    }
    datos.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return datos


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver los descuentos y de dar de alta."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-87)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_alta(usuario):
    """El empleado conserva el permiso de ver los descuentos, pero no el de alta."""
    usuario.roles.set([rol_sin_permiso("descuentos.alta_descuento_plazo")])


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
# 4. ACCESO AL ALTA — CU-87 (precondición), D-190
# ############################################################################


TODOS_LOS_PEDIDOS = [
    (URL_FORMULARIO, "get"),
    (URL_BUSCAR, "get"),
    (URL_SELECCIONAR, "post"),
    (URL_GUARDAR, "post"),
    (URL_CANCELAR, "post"),
    (URL_CONFIRMAR, "post"),
]


class TestAccesoAltaPlazo:
    @pytest.mark.parametrize("url, metodo", TODOS_LOS_PEDIDOS)
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db, url, metodo):
        """[CP-370]"""
        respuesta = getattr(client, metodo)(reverse(url))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_de_alta_segun_el_permiso(self, request, cliente, con_permiso):
        """[CP-371]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_alta")

        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS), {"pestana": "plazo"}))

        assert (reverse(URL_FORMULARIO) in contenido) is con_permiso

    def test_sin_el_permiso_de_alta(self, cliente, paquete, sin_permiso_de_alta, anuncios):
        """[CP-372]"""
        datos = formulario([paquete])

        respuestas = [
            cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true"),
            buscar(cliente, "tornillos"),
            seleccionar(cliente, "TOR001"),
            enviar(cliente, URL_GUARDAR, datos),
            enviar(cliente, URL_CANCELAR, datos),
            enviar(cliente, URL_CONFIRMAR, datos),
        ]

        for respuesta in respuestas:
            contenido = pagina(respuesta)
            assert "no tiene acceso" in contenido
            assert "caja de tornillos 6x40" not in contenido
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []


# ############################################################################
# 5. PRODUCTOS DEL DESCUENTO — CU-87 pasos 2 y 4, CO-95, CO-96, D-193
# ############################################################################


class TestProductosDelAltaPlazo:
    def test_formulario_vacio(self, cliente, db):
        """[CP-373]"""
        respuesta = cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true")

        assert set(respuesta.context["form"].fields) == CAMPOS
        assert lista(respuesta) == []
        assert "está seguro" not in pagina(respuesta)

    @pytest.mark.parametrize(
        "texto, esperados",
        [
            ("tornillos", {"tor001", "tor002"}),  # por nombre
            ("TORNILLOS", {"tor001", "tor002"}),  # sin distinguir mayúsculas
            ("tor00", {"tor001", "tor002"}),  # por código, contiene el texto
            ("cemento", {"cem001", "cem001f"}),  # los dos tipos de producto
            ("", set()),  # sin texto no sugiere nada
            ("  tornillos  ", {"tor001", "tor002"}),  # sin los espacios de los extremos
        ],
    )
    def test_buscar_productos(
        self, cliente, paquete, otro_paquete, fraccionado_por_peso, texto, esperados
    ):
        """[CP-374]"""
        dado_de_baja = ProductoEmpaquetado.crear(
            **{
                "nombre": "Tornillos viejos",
                "cod_producto": "TOR009",
                "marca": paquete.marca,
                "modelo": paquete.modelo,
                "categoria": paquete.categoria,
                "tamano": paquete.tamano,
                "tipo_medicion": "Unidades",
                "es_fraccionable": False,
                "es_expirable": False,
                "cant_paquete": Decimal("100"),
            }
        )
        ProductoEmpaquetado.objects.filter(pk=dado_de_baja.pk).update(baja=True)

        contenido = pagina(buscar(cliente, texto))

        codigos = set(re.findall(r"\b(tor00\d|cem001f?)\b", contenido))
        assert codigos == esperados
        assert "tor009" not in contenido  # dado de baja

    def test_hasta_ocho_sugerencias(self, cliente, datos_paquete):
        """[CP-375]"""
        for numero in range(1, 11):
            ProductoEmpaquetado.crear(
                **dict(datos_paquete, nombre=f"Clavo {numero:02d}", cod_producto=f"CLV{numero:03d}")
            )

        contenido = pagina(buscar(cliente, "clavo"))

        assert len(set(re.findall(r"\bclv0\d\d\b", contenido))) == 8

    def test_seleccionar_agrega_el_producto_a_la_lista(self, cliente, paquete, otro_paquete):
        """[CP-376]"""
        primera = seleccionar(cliente, "TOR001")
        segunda = seleccionar(cliente, "TOR002", en_la_lista=[paquete])

        assert lista(primera) == [paquete.pk]
        assert lista(segunda) == [paquete.pk, otro_paquete.pk]
        contenido = pagina(segunda)
        for dato in ("caja de tornillos 6x40", "tor001", "caja de tornillos 8x60", "tor002"):
            assert dato in contenido

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja"])
    def test_seleccionar_un_producto_que_no_existe(self, cliente, paquete, otro_paquete, caso):
        """[CP-377]"""
        if caso == "dado_de_baja":
            ProductoEmpaquetado.objects.filter(pk=otro_paquete.pk).update(baja=True)
        codigo = "TOR002" if caso == "dado_de_baja" else "XXX999"

        respuesta = seleccionar(cliente, codigo, en_la_lista=[paquete])

        assert "no existe" in pagina(respuesta)
        assert lista(respuesta) == [paquete.pk]  # la lista no cambia

    def test_seleccionar_un_producto_que_ya_esta_en_la_lista(self, cliente, paquete):
        """[CP-378]"""
        respuesta = seleccionar(cliente, "TOR001", en_la_lista=[paquete])

        assert "ya está en la lista" in pagina(respuesta)
        assert lista(respuesta) == [paquete.pk]  # no se repite


# ############################################################################
# 6. ALTA DE DESCUENTO POR PLAZO (PANTALLA) — CU-87, CO-97, D-191, D-192, D-194
# ############################################################################


class TestAltaPlazo:
    def test_guardar_pide_confirmacion_sin_registrar(self, cliente, paquete, anuncios):
        """[CP-379]"""
        contenido = pagina(enviar(cliente, URL_GUARDAR, formulario([paquete])))

        assert "está seguro" in contenido
        assert "&quot;verano&quot;" in contenido
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []

    def test_cancelar_vuelve_al_formulario_con_los_datos(
        self, cliente, paquete, otro_paquete, anuncios
    ):
        """[CP-380]"""
        respuesta = enviar(cliente, URL_CANCELAR, formulario([paquete, otro_paquete]))

        form = respuesta.context["form"]
        assert form["nombre_desc"].value() == "Verano"
        assert str(form["porcentaje_desc"].value()) == "20"
        assert form["fecha_inicio"].value() == "01/01"
        assert form["fecha_finalizacion"].value() == "31/03"
        assert lista(respuesta) == [paquete.pk, otro_paquete.pk]
        assert "caja de tornillos 8x60" in pagina(respuesta)
        assert "está seguro" not in pagina(respuesta)
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []

    def test_confirmar_registra_el_descuento(
        self, cliente, usuario, paquete, otro_paquete, anuncios
    ):
        """[CP-381]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, formulario([paquete, otro_paquete]))

        # La pantalla de descuentos se recarga (con los filtros que tenía).
        assert respuesta.headers.get("HX-Refresh") == "true"
        descuento = DescPorPlazo.objects.get()
        assert descuento.nombre_desc == "Verano"
        assert descuento.porcentaje_desc == 20
        assert (descuento.dia_inicio, descuento.mes_inicio) == (1, 1)
        assert (descuento.dia_finalizacion, descuento.mes_finalizacion) == (31, 3)
        assert descuento.estado_desc == Descuento.EstadoDescuento.ACTIVO
        assert {p.pk for p in descuento.productos.all()} == {paquete.pk, otro_paquete.pk}
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de descuento por plazo",
                "detalle": "Verano",
                "exito": True,
                "error": None,
            }
        ]
        # Al recargarse, el mensaje aparece arriba de la lista de descuentos.
        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS)))
        mensaje = "descuento &quot;verano&quot; creado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-descuentos"')

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"nombre_desc": None}, "nombre_desc"),
            ({"nombre_desc": "x" * 51}, "nombre_desc"),
            ({"porcentaje_desc": None}, "porcentaje_desc"),
            ({"porcentaje_desc": "0"}, "porcentaje_desc"),
            ({"porcentaje_desc": "100"}, "porcentaje_desc"),
            ({"porcentaje_desc": "2.5"}, "porcentaje_desc"),
            ({"porcentaje_desc": "abc"}, "porcentaje_desc"),
            ({"fecha_inicio": None}, "fecha_inicio"),
            ({"fecha_inicio": "1503"}, "fecha_inicio"),  # sin el formato DD/MM
            ({"fecha_inicio": "15-03"}, "fecha_inicio"),
            ({"fecha_inicio": "aa/bb"}, "fecha_inicio"),
            ({"fecha_inicio": "15/13"}, "fecha_inicio"),  # mes fuera de 1 a 12
            ({"fecha_inicio": "15/00"}, "fecha_inicio"),
            ({"fecha_inicio": "32/01"}, "fecha_inicio"),  # día inexistente
            ({"fecha_inicio": "31/04"}, "fecha_inicio"),
            ({"fecha_inicio": "00/05"}, "fecha_inicio"),
            ({"fecha_finalizacion": None}, "fecha_finalizacion"),
            ({"fecha_finalizacion": "30/02"}, "fecha_finalizacion"),
            ({"productos": []}, "productos"),  # CU-87 excepción 6
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, paquete, anuncios, cambios, campo
    ):
        """[CP-382]"""
        respuesta = enviar(cliente, URL_GUARDAR, formulario([paquete], **cambios))

        assert campo in errores(respuesta)
        assert "está seguro" not in pagina(respuesta)
        if campo == "productos":
            assert "al menos un producto" in pagina(respuesta)
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios, guardado",
        [
            ({"porcentaje_desc": "1"}, {"porcentaje_desc": 1}),
            ({"porcentaje_desc": "99"}, {"porcentaje_desc": 99}),
            ({"nombre_desc": "x" * 50}, {"nombre_desc": "x" * 50}),
            ({"fecha_inicio": "29/02"}, {"dia_inicio": 29, "mes_inicio": 2}),
            ({"fecha_inicio": "1/3"}, {"dia_inicio": 1, "mes_inicio": 3}),  # uno o dos dígitos
            (  # cruza el fin de año
                {"fecha_inicio": "01/12", "fecha_finalizacion": "28/02"},
                {"dia_finalizacion": 28, "mes_finalizacion": 2},
            ),
            (  # un solo día
                {"fecha_inicio": "15/03", "fecha_finalizacion": "15/03"},
                {"dia_inicio": 15, "dia_finalizacion": 15},
            ),
        ],
    )
    def test_valores_limite_validos(self, cliente, paquete, cambios, guardado):
        """[CP-383]"""
        datos = formulario([paquete], **cambios)

        assert "está seguro" in pagina(enviar(cliente, URL_GUARDAR, datos))
        enviar(cliente, URL_CONFIRMAR, datos)

        descuento = DescPorPlazo.objects.get()
        for campo, valor in guardado.items():
            assert getattr(descuento, campo) == valor, campo

    @pytest.mark.parametrize("caso", ["dado_de_baja", "inexistente"])
    def test_al_confirmar_un_producto_ya_no_es_valido(
        self, cliente, paquete, otro_paquete, anuncios, caso
    ):
        """[CP-384]"""
        datos = formulario([paquete, otro_paquete])
        enviar(cliente, URL_GUARDAR, datos)
        if caso == "dado_de_baja":  # otro usuario lo da de baja mientras tanto
            ProductoEmpaquetado.objects.filter(pk=otro_paquete.pk).update(baja=True)
        else:  # llega un producto que no existe (por ejemplo, desde una pantalla vieja)
            datos["productos"] = [paquete.pk, 999999]

        respuesta = enviar(cliente, URL_CONFIRMAR, datos)

        assert "HX-Refresh" not in respuesta.headers
        assert "productos" in errores(respuesta)
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []

    def test_falla_inesperada_al_registrar(self, cliente, usuario, paquete, anuncios):
        """[CP-385]"""
        with patch.object(DescPorPlazo, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_CONFIRMAR, formulario([paquete]))

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert not DescPorPlazo.objects.exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de descuento por plazo",
                "detalle": "Verano",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS)))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-descuentos"')


# ############################################################################
# 21. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-413, D-415, D-416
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


class TestDatosControladosAltaPlazo:
    def test_cancelar_con_los_datos_validados(self, cliente, paquete, otro_paquete, anuncios):
        """[CP-810] paso 1"""
        enviados = formulario([otro_paquete, paquete, otro_paquete], fecha_inicio="1/1")

        respuesta = enviar(cliente, URL_CANCELAR, enviados)

        form = respuesta.context["form"]
        assert not form.errors
        assert form["nombre_desc"].value() == "Verano"
        assert str(form["porcentaje_desc"].value()) == "20"
        assert form["fecha_inicio"].value() == "01/01"
        assert form["fecha_finalizacion"].value() == "31/03"
        assert lista(respuesta) == [otro_paquete.pk, paquete.pk]
        assert "está seguro" not in pagina(respuesta)
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"porcentaje_desc": "abc"}, "porcentaje_desc"),
            ({"fecha_finalizacion": "31/13"}, "fecha_finalizacion"),
            ({}, "productos"),
        ],
        ids=["porcentaje", "fecha", "producto_inexistente"],
    )
    def test_cancelar_con_datos_alterados(self, cliente, paquete, anuncios, cambios, campo):
        """[CP-810] paso 2"""
        enviados = formulario([paquete], **cambios)
        if campo == "productos":
            enviados["productos"] = [paquete.pk, 999999]

        respuesta = enviar(cliente, URL_CANCELAR, enviados)

        assert campo in errores(respuesta)
        assert lista(respuesta) == [paquete.pk]
        assert "está seguro" not in pagina(respuesta)
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []

    def test_la_confirmacion_lleva_los_datos_validados(
        self, cliente, paquete, otro_paquete, anuncios
    ):
        """[CP-813]"""
        enviados = formulario(
            [otro_paquete, paquete, otro_paquete],
            nombre_desc="  Verano  ",
            porcentaje_desc="020",
            fecha_inicio="1/1",
            fecha_finalizacion="31/3",
        )
        enviados["baja"] = "1"

        respuesta = enviar(cliente, URL_GUARDAR, enviados)

        assert "está seguro" in pagina(respuesta)
        assert ocultos(respuesta) == {
            "nombre_desc": ["Verano"],
            "porcentaje_desc": ["20"],
            "fecha_inicio": ["01/01"],
            "fecha_finalizacion": ["31/03"],
            "productos": [str(otro_paquete.pk), str(paquete.pk)],
        }
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []

    def test_agregar_un_producto_con_la_lista_alterada(self, cliente, paquete, otro_paquete):
        """[CP-815]"""
        datos = {"cod_producto": "TOR002", "productos": [paquete.pk, "abc", 999999, paquete.pk]}

        respuesta = enviar(cliente, URL_SELECCIONAR, datos)

        assert lista(respuesta) == [paquete.pk, otro_paquete.pk]
        contenido = pagina(respuesta)
        assert "no existe" not in contenido
        assert "ya está en la lista" not in contenido


# ############################################################################
# 25. CAJA BLANCA DEL ALTA POR PLAZO — D-914
# ############################################################################


class TestCajaBlancaAltaPlazo:
    def test_al_registrar_el_modelo_rechaza_un_producto(
        self, cliente, paquete, otro_paquete, anuncios
    ):
        """[CP-1640]"""
        crear = DescPorPlazo.crear

        def con_una_baja_en_el_medio(*args, **kwargs):
            # Entre la validación del formulario y el registro, otro usuario da de baja TOR002.
            ProductoEmpaquetado.objects.filter(pk=otro_paquete.pk).update(baja=True)
            return crear(*args, **kwargs)

        with patch.object(DescPorPlazo, "crear", side_effect=con_una_baja_en_el_medio):
            respuesta = enviar(cliente, URL_CONFIRMAR, formulario([paquete, otro_paquete]))

        assert "HX-Refresh" not in respuesta.headers
        assert "productos" in errores(respuesta)
        assert not DescPorPlazo.objects.exists()
        assert anuncios == []


# ############################################################################
# 26. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-87, D-949
# ############################################################################


class TestRecorridoCompletoDelAltaPlazo:
    @freeze_time("2026-02-15 13:00:00")
    def test_recorrido_completo_del_alta_de_un_descuento_por_plazo(
        self, cliente, usuario, paquete, otro_paquete, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1706]"""
        Cliente.crear("Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100")

        # 1. El botón de la pantalla abre el formulario, con la lista vacía.
        assert reverse(URL_FORMULARIO) in pagina(cliente.get(reverse(URL_DESCUENTOS)))
        formulario_vacio = cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true")
        assert set(formulario_vacio.context["form"].fields) == CAMPOS
        assert lista(formulario_vacio) == []

        # 2. Buscar y elegir los productos.
        sugerencias = pagina(buscar(cliente, "tornillos"))
        assert "tor001" in sugerencias and "tor002" in sugerencias
        con_uno = seleccionar(cliente, "TOR001")
        con_dos = seleccionar(cliente, "TOR002", en_la_lista=[paquete])
        assert lista(con_uno) == [paquete.pk]
        assert lista(con_dos) == [paquete.pk, otro_paquete.pk]

        # 3. "Guardar" pide la confirmación sin registrar.
        datos = formulario([paquete, otro_paquete])
        assert "está seguro" in pagina(enviar(cliente, URL_GUARDAR, datos))
        assert not DescPorPlazo.objects.exists()

        # 4. "Confirmar" registra el descuento, recarga, lo anuncia y sale la promoción.
        with django_capture_on_commit_callbacks(execute=True):
            respuesta = enviar(cliente, URL_CONFIRMAR, datos)
        assert respuesta.headers.get("HX-Refresh") == "true"
        descuento = DescPorPlazo.objects.get()
        assert (
            descuento.nombre_desc,
            descuento.porcentaje_desc,
            descuento.dia_inicio,
            descuento.mes_inicio,
            descuento.dia_finalizacion,
            descuento.mes_finalizacion,
            descuento.estado_desc,
        ) == ("Verano", 20, 1, 1, 31, 3, Descuento.EstadoDescuento.ACTIVO)
        assert {p.pk for p in descuento.productos.all()} == {paquete.pk, otro_paquete.pk}
        assert [
            (a["usuario"], a["operacion"], a["exito"])
            for a in anuncios
            if a["operacion"] == "Alta de descuento por plazo"
        ] == [(usuario, "Alta de descuento por plazo", True)]
        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS)))
        mensaje, tabla = contenido.split('id="tabla-descuentos"', 1)
        assert "creado con éxito" in mensaje
        assert "verano" in tabla
        assert [correo.to for correo in mail.outbox] == [["carlos.benitez@correo.com"]]
