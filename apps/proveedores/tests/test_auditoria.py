"""
Pruebas de los logs de auditoría de proveedores (paso 2e de auditoría) — Gestión Gama.

Cada operación de proveedores se hace por su pantalla (la respuesta, por el
enlace del proveedor; el catálogo, también por correo; el cierre de las
consultas, por su tarea), como en las pruebas de cada pantalla, y se verifica
su log: el tipo, la operación, el módulo, el usuario y las instancias anterior
y posterior. Usan las mismas ayudas que las pruebas de cada pantalla. El
reloj, fijo; los correos, los de prueba de Django.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1167 a D-1175
(docs/Auditoria/pruebas/PRUEBAS_auditoria_proveedores_pedidos.md), con D-1136
a D-1166.
"""

import json
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.pedidos.tests.conftest import guardar_catalogo
from apps.proveedores.buzon import INESPERADO, procesar_correo
from apps.proveedores.models import Consulta, ItemCatalogoPrecios, RespuestaProveedor
from apps.proveedores.tasks import cerrar_consultas_vencidas
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.ventas.tests.conftest import vender

from . import test_buzon as buzon
from . import test_vistas_abm as abm
from . import test_vistas_catalogo as con_catalogo
from . import test_vistas_consulta_manual as consulta_manual
from . import test_vistas_grafico as grafico
from . import test_vistas_respuesta as respuesta
from . import test_vistas_ver_catalogo as ver_catalogo
from .catalogos import xlsx
from .conftest import huella

pytestmark = pytest.mark.django_db

AHORA = "2026-11-22 10:00:00-03:00"
PEREZ = {
    "nombre_proveedor": "Distribuidora Pérez S.R.L.",
    "correo_proveedor": "ventas@perez.com.ar",
    "direccion_proveedor": "Av. San Martín 1234, Salta",
    "telefono_proveedor": "3874123456",
}
LOPEZ = {
    "nombre_proveedor": "López Herramientas",
    "correo_proveedor": "contacto@lopez.com",
    "direccion_proveedor": "",
    "telefono_proveedor": "",
}
DOS_FILAS = [("LT-01/b", "Caja de tornillos 6x40", 950), ("MR-22", "Martillo carpintero", 4200)]
TRES_FILAS = [
    ("LT-01/b", "Caja de tornillos 6x40", 990),
    ("MR-22", "Martillo carpintero", 4200),
    ("CL-05", "Caja de clavos 2 pulgadas", 1500),
]


# ---------------------------------------------------------------------------- ayudas


def logs(operacion=None):
    """Los logs (de la operación, si se indica), en el orden en que se registraron."""
    todos = LogAuditoria.objects.order_by("pk")
    return list(todos if operacion is None else todos.filter(operacion=operacion))


def el_log(operacion):
    """El único log de la operación."""
    [log] = logs(operacion)
    return log


def de(log, quien, tipo):
    """El log es de ese tipo, del módulo de proveedores y de quien la hizo (o del sistema)."""
    nombre = "Sistema" if quien is None else f"{quien.nombre_usuario} {quien.apellido_usuario}"
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Proveedores",
        quien,
        nombre,
    )


def filas(instancia):
    """Las filas del catálogo de una instancia, por el código del proveedor."""
    return {fila["cod_prod_prov"]: fila for fila in instancia["catálogo"]["filas"]}


def falla_el_log(monkeypatch, cuando=lambda log: True):
    """Guardar un log falla si cumple la condición; los demás se guardan."""
    guardar = LogAuditoria.save

    def save(log, *args, **kwargs):
        if cuando(log):
            raise RuntimeError("no se pudo guardar el log")
        return guardar(log, *args, **kwargs)

    monkeypatch.setattr(LogAuditoria, "save", save)


def consultar(gerente, proveedores, productos):
    """
    Registra la consulta de la gerente, enviada a esos proveedores, con el
    código de enlace de cada uno: "enlace-<pk del proveedor>".
    """
    consulta = Consulta.consultar(
        gerente, proveedores, productos, "Necesitamos reponer antes del viernes"
    )
    for proveedor in proveedores:
        RespuestaProveedor.objects.filter(consulta=consulta, proveedor=proveedor).update(
            codigo_enlace=huella(f"enlace-{proveedor.pk}"), enviado=True
        )
    return consulta


def responder(proveedor, marcas, precios=None):
    """El proveedor responde desde su enlace."""
    return respuesta.enviar(
        Client(),
        respuesta.URL_APLICAR,
        respuesta.datos(marcas, precios),
        codigo=f"enlace-{proveedor.pk}",
    )


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    """Los archivos que se guardan van a una carpeta temporal de la prueba."""
    settings.MEDIA_ROOT = str(tmp_path)
    settings.URL_DEL_SISTEMA = "http://gama.prueba"
    return tmp_path


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def navegador(client, gerente, reloj):
    """El navegador con la sesión de la gerente, iniciada a la hora del reloj."""
    client.force_login(gerente)
    return client


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def productos(db):
    """
    TOR001 "Caja de tornillos 6x40" (stock 40, umbral 10, reposición 20),
    MAR001 "Martillo carpintero" (stock 30) y CLV001 "Caja de clavos 2
    pulgadas" (precio de compra 1000,00), con su fraccionado CLV001F.
    """
    FormulaCalculo.obtener_formula()
    comunes = {
        "marca": Marca.objects.create(nombre="Bahco"),
        "modelo": Modelo.objects.create(nombre="B640"),
        "categoria": Categoria.objects.create(nombre="Fijaciones"),
        "tamano": Tamano.objects.create(nombre="Mediano"),
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "es_expirable": False,
        "cant_reposicion": 20,
        "umbral_minimo": 10,
    }
    return {
        "tornillos": ProductoEmpaquetado.crear(
            nombre="Caja de tornillos 6x40",
            cod_producto="TOR001",
            es_fraccionable=False,
            cant_paquete=Decimal("100"),
            cant_stock=Decimal("40"),
            **comunes,
        ),
        "martillo": ProductoEmpaquetado.crear(
            nombre="Martillo carpintero",
            cod_producto="MAR001",
            es_fraccionable=False,
            cant_paquete=Decimal("1"),
            cant_stock=Decimal("30"),
            **comunes,
        ),
        "clavos": ProductoEmpaquetado.crear(
            nombre="Caja de clavos 2 pulgadas",
            cod_producto="CLV001",
            es_fraccionable=True,
            cod_fraccionable="CLV001F",
            cant_paquete=Decimal("100"),
            cant_stock=Decimal("30"),
            **comunes,
        ),
    }


@pytest.fixture
def perez(productos):
    """Distribuidora Pérez, activa, con el catálogo de dos filas (LT-01/b y MR-22)."""
    from apps.proveedores.models import Proveedor

    proveedor = Proveedor.crear(
        PEREZ["nombre_proveedor"],
        PEREZ["correo_proveedor"],
        PEREZ["direccion_proveedor"],
        PEREZ["telefono_proveedor"],
    )
    guardar_catalogo(
        proveedor,
        [
            ("LT-01/b", "Caja de tornillos 6x40", "TOR001", "950.00"),
            ("MR-22", "Martillo carpintero", "MAR001", "4200.00"),
        ],
    )
    return proveedor


@pytest.fixture
def lopez(db):
    """López Herramientas, activo, sin teléfono ni catálogo."""
    from apps.proveedores.models import Proveedor

    return Proveedor.crear(LOPEZ["nombre_proveedor"], LOPEZ["correo_proveedor"], "", "")


# ############################################################################
# 1. LOS PROVEEDORES Y SU CATÁLOGO — D-1167 a D-1169, D-1171
# ############################################################################


class TestLosProveedores:
    def test_el_alta_de_un_proveedor(self, navegador, gerente, productos):
        """[CP-2115]"""
        # Paso 1: sin catálogo.
        abm.enviar(navegador, abm.URL_APLICAR_ALTA, LOPEZ)

        log = el_log("Alta de proveedor")
        assert de(log, gerente, "Alta")
        assert log.instancia_anterior is None
        proveedor = log.instancia_posterior["proveedor"]
        assert (
            proveedor["nombre_proveedor"],
            proveedor["correo_proveedor"],
            proveedor["baja"],
        ) == (
            "López Herramientas",
            "contacto@lopez.com",
            False,
        )
        assert logs("Actualización de catálogo") == []

        # Paso 2: con su catálogo, dos logs.
        confirmacion = con_catalogo.enviar(
            navegador,
            con_catalogo.URL_CONFIRMAR_ALTA,
            dict(PEREZ, archivo_excel=xlsx(DOS_FILAS)),
        )
        con_catalogo.enviar(
            navegador, con_catalogo.URL_APLICAR_ALTA, con_catalogo.ocultos(confirmacion)
        )

        assert logs("Alta de proveedor")[1].instancia_posterior["proveedor"][
            "nombre_proveedor"
        ] == ("Distribuidora Pérez S.R.L.")
        catalogo = el_log("Actualización de catálogo")
        assert de(catalogo, gerente, "Modificación")
        assert catalogo.instancia_anterior is None
        assert catalogo.instancia_posterior["catálogo"]["proveedor"] == PEREZ["nombre_proveedor"]
        nuevas = filas(catalogo.instancia_posterior)
        assert set(nuevas) == {"LT-01/b", "MR-22"}
        assert (nuevas["LT-01/b"]["cod_producto"], nuevas["LT-01/b"]["precio_compra"]) == (
            "TOR001",
            "950.00",
        )
        assert catalogo.instancia_posterior["catálogo"]["archivo"] == "lista_perez.xlsx"

    def test_la_modificacion_y_la_baja_de_un_proveedor(self, navegador, gerente, lopez):
        """[CP-2116]"""
        abm.enviar(
            navegador,
            abm.URL_APLICAR_EDICION,
            abm.datos_modificacion(lopez, telefono_proveedor="3874777888"),
            lopez.pk,
        )

        log = el_log("Modificación de proveedor")
        assert de(log, gerente, "Modificación")
        assert (
            log.instancia_anterior["proveedor"]["telefono_proveedor"],
            log.instancia_posterior["proveedor"]["telefono_proveedor"],
        ) == ("", "3874777888")
        assert logs("Actualización de catálogo") == []

        abm.enviar(navegador, abm.URL_APLICAR_BAJA, {"password": "Ferre#2026"}, lopez.pk)

        log = el_log("Baja de proveedor")
        assert de(log, gerente, "Baja")
        assert (
            log.instancia_anterior["proveedor"]["baja"],
            log.instancia_posterior["proveedor"]["baja"],
        ) == (False, True)


class TestElCatalogo:
    def test_la_actualizacion_del_catalogo_por_correo(self, gerente, perez, reloj):
        """[CP-2117]"""
        procesar_correo(
            buzon.correo(
                "ventas@perez.com.ar", adjuntos=[("lista.xlsx", buzon.catalogo(TRES_FILAS))]
            )
        )

        log = el_log("Actualización de catálogo")
        assert de(log, None, "Modificación")
        for instancia in (log.instancia_anterior, log.instancia_posterior):
            assert instancia["catálogo"]["proveedor"] == PEREZ["nombre_proveedor"]
        antes, despues = filas(log.instancia_anterior), filas(log.instancia_posterior)
        assert set(antes) == {"LT-01/b"}
        assert antes["LT-01/b"]["precio_compra"] == "950.00"
        assert set(despues) == {"LT-01/b", "CL-05"}
        assert despues["LT-01/b"]["precio_compra"] == "990.00"
        assert (despues["CL-05"]["cod_producto"], despues["CL-05"]["precio_compra"]) == (
            "CLV001",
            "1500.00",
        )
        assert log.instancia_posterior["catálogo"]["archivo"] == "lista.xlsx"

    def test_si_falla_el_log_del_catalogo_por_correo(
        self, gerente, perez, reloj, anuncios, monkeypatch
    ):
        """[CP-2118]"""
        falla_el_log(monkeypatch)

        procesar_correo(
            buzon.correo(
                "ventas@perez.com.ar", adjuntos=[("lista.xlsx", buzon.catalogo(TRES_FILAS))]
            )
        )

        guardadas = dict(
            ItemCatalogoPrecios.objects.filter(catalogo__proveedor=perez).values_list(
                "cod_prod_prov", "precio_compra"
            )
        )
        assert guardadas == {"LT-01/b": Decimal("950.00"), "MR-22": Decimal("4200.00")}
        assert logs() == []
        avisos = [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios]
        assert (
            "Catálogo rechazado",
            f"Distribuidora Pérez S.R.L. (lista.xlsx): {INESPERADO}",
            True,
        ) in avisos
        assert [a for a in anuncios if a["operacion"] == "Actualización de catálogo"] != []
        assert all(
            not a["exito"] for a in anuncios if a["operacion"] == "Actualización de catálogo"
        )

    def test_la_modificacion_manual_del_catalogo(self, navegador, gerente, perez):
        """[CP-2119]"""
        ver_catalogo.enviar_edicion(
            navegador,
            ver_catalogo.URL_APLICAR_CATALOGO,
            perez.pk,
            ver_catalogo.envio(perez, ("MR-22", "MAR001", "Martillo carpintero", "4350.00")),
        )

        log = el_log("Modificación manual de catálogo")
        assert de(log, gerente, "Modificación")
        for instancia in (log.instancia_anterior, log.instancia_posterior):
            assert instancia["catálogo"]["proveedor"] == PEREZ["nombre_proveedor"]
        antes, despues = filas(log.instancia_anterior), filas(log.instancia_posterior)
        assert set(antes) == set(despues) == {"MR-22"}
        assert (antes["MR-22"]["precio_compra"], despues["MR-22"]["precio_compra"]) == (
            "4200.00",
            "4350.00",
        )

    def test_la_aplicacion_del_precio_de_compra(self, navegador, gerente, perez, productos):
        """[CP-2120]"""
        clavos = productos["clavos"]
        fila = ItemCatalogoPrecios.objects.create(
            catalogo=perez.catalogo,
            cod_prod_prov="CL-05",
            nombre_producto="Caja de clavos 2 pulgadas",
            cod_producto="CLV001",
            precio_compra=Decimal("1500.00"),
        )

        grafico.aplicar(navegador, grafico.ocultos(grafico.confirmar(navegador, fila, clavos)))

        log = el_log("Aplicación de precio de compra")
        assert de(log, gerente, "Modificación")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert (antes["producto"]["precio_compra"], despues["producto"]["precio_compra"]) == (
            "1000.00",
            "1500.00",
        )
        assert antes["producto"]["precio_venta"] != despues["producto"]["precio_venta"]
        assert antes["fraccionado"]["cod_producto"] == "CLV001F"
        assert antes["fraccionado"]["precio_venta"] != despues["fraccionado"]["precio_venta"]


# ############################################################################
# 2. LAS CONSULTAS DE DISPONIBILIDAD — D-1167, D-1170, D-1171
# ############################################################################


class TestLasConsultas:
    def test_la_consulta_de_disponibilidad(self, navegador, gerente, perez, lopez, productos):
        """[CP-2121]"""
        enviados = consulta_manual.datos(
            [perez, lopez],
            [(productos["tornillos"], 20), (productos["martillo"], 5)],
            mensaje="Necesitamos reponer antes del viernes",
        )
        confirmacion = consulta_manual.pedido(navegador, consulta_manual.URL_CONFIRMAR, enviados)
        consulta_manual.aplicar(navegador, consulta_manual.ocultos(confirmacion))

        log = el_log("Consulta de disponibilidad")
        assert de(log, gerente, "Alta")
        assert log.instancia_anterior is None
        consulta = log.instancia_posterior["consulta"]
        assert (consulta["cod_consulta"], consulta["estado"], consulta["es_automatica"]) == (
            "CON-00000001",
            "Pendiente",
            False,
        )
        assert consulta["mensaje"] == "Necesitamos reponer antes del viernes"
        assert consulta["proveedores"] == ["Distribuidora Pérez S.R.L.", "López Herramientas"]
        assert consulta["productos"] == [
            {"cod_producto": "TOR001", "nombre": "Caja de tornillos 6x40", "cant_solicitada": 20},
            {"cod_producto": "MAR001", "nombre": "Martillo carpintero", "cant_solicitada": 5},
        ]
        guardado = json.dumps(log.instancia_posterior)
        for codigo in RespuestaProveedor.objects.values_list("codigo_enlace", flat=True):
            assert codigo not in guardado

    def test_la_reposicion_automatica(
        self, gerente, perez, productos, reloj, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-2122] paso 1"""
        tornillos = productos["tornillos"]
        ProductoEmpaquetado.objects.filter(pk=tornillos.pk).update(cant_stock=Decimal("12"))

        with django_capture_on_commit_callbacks(execute=True):
            vender(gerente, [("TOR001", Decimal("5"))], timezone.now())

        log = el_log("Reposición automática")
        assert de(log, None, "Alta")
        assert log.instancia_anterior is None
        consulta = log.instancia_posterior["consulta"]
        assert (consulta["estado"], consulta["es_automatica"], consulta["mensaje"]) == (
            "Pendiente",
            True,
            "",
        )
        assert consulta["proveedores"] == ["Distribuidora Pérez S.R.L."]
        assert consulta["productos"] == [
            {"cod_producto": "TOR001", "nombre": "Caja de tornillos 6x40", "cant_solicitada": 20}
        ]

    def test_si_falla_el_log_de_la_reposicion(
        self,
        gerente,
        perez,
        productos,
        reloj,
        anuncios,
        monkeypatch,
        django_capture_on_commit_callbacks,
    ):
        """[CP-2122] paso 2"""
        tornillos = productos["tornillos"]
        ProductoEmpaquetado.objects.filter(pk=tornillos.pk).update(cant_stock=Decimal("12"))
        falla_el_log(monkeypatch, lambda log: log.operacion == "Reposición automática")

        with django_capture_on_commit_callbacks(execute=True):
            vender(gerente, [("TOR001", Decimal("5"))], timezone.now())

        tornillos.refresh_from_db()
        assert tornillos.cant_stock == 7
        assert not Consulta.objects.exists()
        assert logs("Reposición automática") == []
        fallidos = [
            a for a in anuncios if a["operacion"] == "Reposición automática" and not a["exito"]
        ]
        assert fallidos != []

    def test_la_respuesta_y_el_cierre_de_la_consulta(self, gerente, perez, lopez, productos, reloj):
        """[CP-2123]"""
        consultar(
            gerente, [perez, lopez], [(productos["tornillos"], 20), (productos["martillo"], 5)]
        )

        # Paso 1: responde Pérez; la consulta sigue pendiente.
        responder(perez, {"TOR001": "si", "MAR001": "no"}, {"TOR001": "950.00"})

        log = el_log("Respuesta de consulta")
        assert de(log, None, "Modificación")
        antes, despues = log.instancia_anterior["respuesta"], log.instancia_posterior["respuesta"]
        assert (antes["estado"], despues["estado"]) == ("Pendiente", "Respondida")
        assert despues["proveedor"] == "Distribuidora Pérez S.R.L."
        assert despues["precio_total_consulta"] == "19000.00"
        assert despues["productos"] == [
            {
                "cod_producto": "TOR001",
                "hay_disponible": True,
                "precio_unit": "950.00",
                "precio_total": "19000.00",
            },
            {
                "cod_producto": "MAR001",
                "hay_disponible": False,
                "precio_unit": None,
                "precio_total": None,
            },
        ]
        assert logs("Cierre de consulta") == []

        # Paso 2: responde López; la consulta se cierra.
        responder(lopez, {"TOR001": "no", "MAR001": "no"})

        assert len(logs("Respuesta de consulta")) == 2
        cierre = el_log("Cierre de consulta")
        assert de(cierre, None, "Modificación")
        assert cierre.pk > logs("Respuesta de consulta")[1].pk
        assert (
            cierre.instancia_anterior["consulta"]["estado"],
            cierre.instancia_posterior["consulta"]["estado"],
        ) == ("Pendiente", "Respondida")

    def test_si_falla_el_log_de_la_respuesta(
        self, gerente, perez, lopez, productos, reloj, monkeypatch
    ):
        """[CP-2124]"""
        consultar(
            gerente, [perez, lopez], [(productos["tornillos"], 20), (productos["martillo"], 5)]
        )
        falla_el_log(monkeypatch)

        pagina = responder(perez, {"TOR001": "si", "MAR001": "no"}, {"TOR001": "950.00"})

        guardada = RespuestaProveedor.objects.get(proveedor=perez)
        assert (guardada.estado, guardada.precio_total_consulta) == ("Pendiente", None)
        assert logs("Respuesta de consulta") == []
        assert respuesta.dice(pagina, respuesta.FALLA)

    def test_si_falla_el_log_del_cierre(
        self, gerente, perez, lopez, productos, reloj, anuncios, monkeypatch
    ):
        """[CP-2134]"""
        consulta = consultar(
            gerente, [perez, lopez], [(productos["tornillos"], 20), (productos["martillo"], 5)]
        )
        responder(perez, {"TOR001": "si", "MAR001": "no"}, {"TOR001": "950.00"})
        falla_el_log(monkeypatch, lambda log: log.operacion == "Cierre de consulta")

        pagina = responder(lopez, {"TOR001": "no", "MAR001": "no"})

        assert RespuestaProveedor.objects.get(proveedor=lopez).estado == "Respondida"
        assert len(logs("Respuesta de consulta")) == 2
        consulta.refresh_from_db()
        assert consulta.estado == "Pendiente"
        assert logs("Cierre de consulta") == []
        assert not respuesta.dice(pagina, respuesta.FALLA)
        assert [
            (a["operacion"], a["exito"]) for a in anuncios if a["operacion"] == "Cierre de consulta"
        ] == [("Cierre de consulta", False)]

    def test_el_cierre_de_una_consulta_por_el_plazo(self, gerente, perez, lopez, productos):
        """[CP-2125]"""
        with freeze_time(AHORA):
            consulta = consultar(
                gerente, [perez, lopez], [(productos["tornillos"], 20), (productos["martillo"], 5)]
            )
            responder(lopez, {"TOR001": "no", "MAR001": "no"})

        with freeze_time("2026-11-24 10:30:00-03:00"):
            cerrar_consultas_vencidas()

        cierre = el_log("Cierre de consulta")
        assert de(cierre, None, "Modificación")
        assert cierre.instancia_anterior["consulta"]["cod_consulta"] == consulta.cod_consulta
        assert (
            cierre.instancia_anterior["consulta"]["estado"],
            cierre.instancia_posterior["consulta"]["estado"],
        ) == ("Pendiente", "Finalizada")
        assert logs("Consulta finalizada") == []

    def test_la_consulta_finalizada_por_el_usuario(
        self, navegador, gerente, perez, lopez, productos
    ):
        """[CP-2126]"""
        consulta = consultar(
            gerente, [perez, lopez], [(productos["tornillos"], 20), (productos["martillo"], 5)]
        )
        responder(perez, {"TOR001": "si", "MAR001": "no"}, {"TOR001": "950.00"})
        responder(lopez, {"TOR001": "no", "MAR001": "no"})

        navegador.post(
            reverse("proveedores:aplicar_finalizar_consulta", args=[consulta.pk]),
            HTTP_HX_REQUEST="true",
        )

        log = el_log("Consulta finalizada")
        assert de(log, gerente, "Modificación")
        assert (
            log.instancia_anterior["consulta"]["estado"],
            log.instancia_posterior["consulta"]["estado"],
        ) == ("Respondida", "Finalizada")
