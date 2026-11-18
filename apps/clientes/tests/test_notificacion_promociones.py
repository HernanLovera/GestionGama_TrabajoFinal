"""
Pruebas de la notificación de las promociones a los clientes — Gestión Gama.

Pruebas de integración del servicio y la tarea de clientes (paso 4 del plan):
el pedido de la notificación, el correo de cada tipo de descuento, el enlace de
reserva y el registro del envío, las fallas y los anuncios.

Fuentes: CU-112, CU-113 (precondición), CU-117, RNF-06, RNF-10, el modelo
relacional (EnlaceReserva, agregada por el autor) y las decisiones del autor
D-454 a D-464.

Del código existente no se toma nada nuevo: los nombres del punto de contacto
(notificar_promocion), del modelo (EnlaceReserva y sus atributos) y de la
configuración (URL_DEL_SISTEMA) son los de D-459 y D-460. La tarea del envío,
enviar_promocion, se corre directamente con la fecha como dato (D-464).

Fronteras simuladas (D-464): los correos quedan guardados en memoria, y la falla
del envío a una dirección se simula con un envío que falla para esa dirección.
"""

import hashlib
import re
from datetime import date
from decimal import Decimal
from smtplib import SMTPException
from unittest.mock import patch

import pytest
from django.urls import reverse
from freezegun import freeze_time
from django.core import mail
from django.core.mail.backends.locmem import EmailBackend
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.clientes.models import Cliente, EnlaceReserva
from apps.clientes.servicios import notificar_promocion
from apps.clientes.tasks import enviar_promocion
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

DIRECCION = "http://gama.prueba"
FEBRERO = date(2026, 2, 15)
NOVIEMBRE = date(2026, 11, 10)
CIERRE = (
    "Podés reservar tu compra con estos precios y descuentos desde el enlace, válido por 24 "
    "horas y de uso único:\n{enlace}\n\n-Gama"
)
CUERPO_PLAZO = (
    "Hola {nombre}:\n\n"
    'Tenemos una nueva promoción disponible para vos: "Verano", con un 20 % de descuento hasta '
    "el 31/03/2026 en los siguientes productos:\n\n"
    "- Caja de tornillos 6x40: antes $2.240,00, ahora $1.792,00.\n"
    "- Caja de tornillos 8x60: antes $2.240,00, ahora $1.792,00.\n\n" + CIERRE
)
CUERPO_EXPIRACION = (
    "Hola Carlos:\n\n"
    'Tenemos una nueva promoción disponible para vos: "Vencimiento latex", con un 25 % de '
    "descuento en Latex interior 4 L: antes $2.240,00, y ahora $1.680,00.\n\n"
    "La oferta estará disponible hasta agotar unidades o hasta las siguientes fechas:\n"
    "- 10 unidades, hasta el 12/11/2026.\n"
    "- 20 unidades, hasta el 15/11/2026.\n\n" + CIERRE
)
CUERPO_GERENTE = (
    'No se pudo enviar la promoción "Verano" a estos clientes:\n'
    "- Laura Fernández (laura.fernandez@correo.com)\n\n"
    "Podés avisarles por otro medio.\n\n-Gama"
)


# ---------------------------------------------------------------------------- ayudas


def enlace_de(correo):
    """El enlace de reserva que lleva el correo, y su código."""
    encontrado = re.search(rf"{re.escape(DIRECCION)}/clientes/reservar/([^/\s]+)/", correo.body)
    assert encontrado, correo.body
    return encontrado.group(0), encontrado.group(1)


def correos_a(direccion):
    return [correo for correo in mail.outbox if correo.to == [direccion]]


def huella(codigo):
    return hashlib.sha256(codigo.encode()).hexdigest()


class EnvioQueFallaPara(EmailBackend):
    """
    Guarda los correos en memoria, como en las pruebas, salvo los dirigidos a
    las direcciones de FALLAN, que fallan como un servidor que no responde.
    """

    FALLAN = set()

    def send_messages(self, messages):
        for mensaje in messages:
            if set(mensaje.to) & self.FALLAN:
                raise SMTPException("el servidor de correo no responde")
        return super().send_messages(messages)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def direccion_del_sistema(settings):
    """La dirección del sistema, fija para las pruebas (D-464)."""
    settings.URL_DEL_SISTEMA = DIRECCION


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
def envio_que_falla(settings):
    """El envío falla para las direcciones que la prueba indique."""
    settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFallaPara"
    EnvioQueFallaPara.FALLAN = set()
    yield EnvioQueFallaPara.FALLAN
    EnvioQueFallaPara.FALLAN = set()


@pytest.fixture
def datos_paquete(db):
    """Datos de un empaquetado: precio de compra 1000, venta 2240,00 (factor 2,24)."""
    FormulaCalculo.obtener_formula()
    return {
        "nombre": "Caja de tornillos 6x40",
        "cod_producto": "TOR001",
        "marca": Marca.objects.create(nombre="Bahco"),
        "modelo": Modelo.objects.create(nombre="B640"),
        "categoria": Categoria.objects.create(nombre="Fijaciones"),
        "tamano": Tamano.objects.create(nombre="6x40 mm"),
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "es_fraccionable": False,
        "es_expirable": False,
        "cant_paquete": Decimal("100"),
        "cant_reposicion": 20,
        "cant_stock": Decimal("40"),
        "umbral_minimo": 10,
    }


@pytest.fixture
def verano(datos_paquete):
    """El plazo activo "Verano" (20 %, del 01/01 al 31/03) con TOR001 y TOR002."""
    tornillos = ProductoEmpaquetado.crear(**datos_paquete)
    otros = ProductoEmpaquetado.crear(
        **dict(datos_paquete, nombre="Caja de tornillos 8x60", cod_producto="TOR002")
    )
    with patch("apps.clientes.servicios.notificar_promocion"):
        return DescPorPlazo.crear([otros, tornillos], "Verano", 20, 1, 1, 31, 3)


def crear_expirable(datos_paquete, stock, lotes):
    """
    LAT004 "Latex interior 4 L", expirable, con el descuento "Vencimiento latex"
    (25 %, 10 días) y esos lotes.
    """
    producto = ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal(stock),
        )
    )
    with patch("apps.clientes.servicios.notificar_promocion"):
        descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, producto)
        descuento.producto.cargar_lotes(lotes, fecha=NOVIEMBRE)
    return descuento


@pytest.fixture
def carlos(db):
    return Cliente.crear("Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100")


@pytest.fixture
def clientes(carlos):
    """Carlos Benítez, Laura Fernández y Diego Romero, activos; Ana Gómez, dada de baja."""
    Cliente.crear("Laura", "Fernández", "33210987", "laura.fernandez@correo.com", "3758465522")
    Cliente.crear("Diego", "Romero", "40112334", "diego.romero@correo.com", "3758498877")
    Cliente.crear("Ana", "Gómez", "28111222", "ana.gomez@correo.com", "3814111222").dar_baja()


@pytest.fixture
def gerente(db):
    return crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")


# ############################################################################
# 5. PEDIDO DE LA NOTIFICACIÓN — D-460
# ############################################################################


class TestPedidoDeLaNotificacion:
    def test_el_pedido_se_envia_en_segundo_plano_despues_de_confirmar(
        self, verano, django_capture_on_commit_callbacks
    ):
        """[CP-896]"""
        with patch("apps.clientes.tasks.enviar_promocion") as tarea:
            with django_capture_on_commit_callbacks(execute=True):
                with transaction.atomic():
                    notificar_promocion(verano)
                    assert not tarea.delay.called  # todavía no se confirmó
            assert [llamada.args for llamada in tarea.delay.call_args_list] == [(verano.pk,)]

            tarea.reset_mock()
            with django_capture_on_commit_callbacks(execute=True):
                with pytest.raises(RuntimeError), transaction.atomic():
                    notificar_promocion(verano)
                    raise RuntimeError("la operación se deshace")
            assert not tarea.delay.called

        assert mail.outbox == []


# ############################################################################
# 6. ENVÍO DE LA PROMOCIÓN — CU-112, RNF-06, D-456, D-457, D-459
# ############################################################################


class TestEnvioDeLaPromocion:
    def test_correo_de_un_descuento_por_plazo(
        self, verano, datos_paquete, clientes, gerente, anuncios
    ):
        """[CP-897]"""
        # TOR003, también en Verano, dado de baja: no aparece en el correo.
        dado_de_baja = ProductoEmpaquetado.crear(
            **dict(datos_paquete, nombre="Caja de tornillos 10x80", cod_producto="TOR003")
        )
        verano.productos.add(dado_de_baja)
        ProductoEmpaquetado.objects.filter(pk=dado_de_baja.pk).update(baja=True)

        enviar_promocion(verano.pk, fecha=FEBRERO)

        destinatarios = sorted(correo.to[0] for correo in mail.outbox)
        assert destinatarios == [
            "carlos.benitez@correo.com",
            "diego.romero@correo.com",
            "laura.fernandez@correo.com",
        ]
        for nombre, direccion in [
            ("Carlos", "carlos.benitez@correo.com"),
            ("Laura", "laura.fernandez@correo.com"),
            ("Diego", "diego.romero@correo.com"),
        ]:
            [correo] = correos_a(direccion)
            enlace, _ = enlace_de(correo)
            assert correo.subject == "Promoción disponible en Gama: Verano"
            assert correo.body.strip() == CUERPO_PLAZO.format(nombre=nombre, enlace=enlace)

    def test_correo_de_un_descuento_por_expiracion(self, datos_paquete, carlos):
        """[CP-898]"""
        latex = crear_expirable(
            datos_paquete,
            "60",
            [
                (Decimal("20"), date(2026, 11, 15)),
                (Decimal("10"), date(2026, 11, 12)),
                (Decimal("30"), date(2026, 12, 30)),
            ],
        )

        enviar_promocion(latex.pk, fecha=NOVIEMBRE)

        [correo] = mail.outbox
        enlace, _ = enlace_de(correo)
        assert correo.to == ["carlos.benitez@correo.com"]
        assert correo.subject == "Promoción disponible en Gama: Vencimiento latex"
        assert correo.body.strip() == CUERPO_EXPIRACION.format(enlace=enlace)

    def test_datos_de_un_producto_por_peso_y_de_un_lote(self, datos_paquete, carlos):
        """[CP-899]"""
        cemento = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                tipo_medicion="Peso",
                cant_paquete=Decimal("25"),
                es_expirable=True,
                es_fraccionable=True,
                cod_fraccionable="CEM001F",
                cant_stock=Decimal("12"),
            )
        )
        suelto = cemento.producto_fraccionado
        type(suelto).objects.filter(pk=suelto.pk).update(cant_stock=Decimal("37.5"))
        suelto.refresh_from_db()
        with patch("apps.clientes.servicios.notificar_promocion"):
            vto_suelto = DescPorExpiracion.crear("Vto cemento suelto", 40, 5, suelto)
            vto_suelto.producto.cargar_lotes(
                [(Decimal("37.5"), date(2026, 11, 12))], fecha=NOVIEMBRE
            )
        latex = crear_expirable(datos_paquete, "1", [(Decimal("1"), date(2026, 11, 12))])
        with patch("apps.clientes.servicios.notificar_promocion"):
            bolsas = DescPorPlazo.crear([cemento], "Cemento", 10, 1, 11, 30, 11)

        enviar_promocion(vto_suelto.pk, fecha=NOVIEMBRE)
        enviar_promocion(latex.pk, fecha=NOVIEMBRE)
        enviar_promocion(bolsas.pk, fecha=NOVIEMBRE)

        por_peso, por_unidades, por_bolsa = mail.outbox
        # El empaquetado se mide por peso pero se vende por bolsa: sin "el kg".
        assert "- Bolsa de cemento 25 kg: antes $2.240,00, ahora $2.016,00." in por_bolsa.body
        assert (
            "en Bolsa de cemento 25 kg - a granel: antes $89,60 el kg, y ahora $53,76 el kg."
            in por_peso.body
        )
        assert "- 37,5 kg, hasta el 12/11/2026." in por_peso.body
        assert "- 1 unidad, hasta el 12/11/2026." in por_unidades.body

    @pytest.mark.parametrize("fecha", [date(2026, 12, 15), date(2027, 1, 10)])
    def test_fecha_limite_de_un_plazo_que_cruza_el_fin_de_anio(self, datos_paquete, carlos, fecha):
        """[CP-900]"""
        tornillos = ProductoEmpaquetado.crear(**datos_paquete)
        with patch("apps.clientes.servicios.notificar_promocion"):
            fin_de_anio = DescPorPlazo.crear([tornillos], "Fin de año", 10, 1, 12, 31, 1)

        enviar_promocion(fin_de_anio.pk, fecha=fecha)

        [correo] = mail.outbox
        assert "hasta el 31/01/2027" in correo.body

    def test_un_enlace_por_cliente_guardado_de_forma_segura(self, verano, clientes):
        """[CP-901]"""
        antes = timezone.now()
        enviar_promocion(verano.pk, fecha=FEBRERO)
        despues = timezone.now()

        codigos = {correo.to[0]: enlace_de(correo)[1] for correo in mail.outbox}
        enlaces = EnlaceReserva.objects.all()
        assert enlaces.count() == 3
        assert len(set(codigos.values())) == 3
        for enlace in enlaces:
            codigo = codigos[enlace.cliente.correo_cliente]
            assert len(codigo) >= 43
            assert enlace.codigo_enlace == huella(codigo)
            assert codigo not in enlace.codigo_enlace
            assert enlace.descuento.pk == verano.pk
            assert enlace.enviado is True
            assert enlace.fecha_hora_uso is None
            assert antes <= enlace.fecha_hora_envio <= despues
        assert not enlaces.filter(cliente__baja=True).exists()

        mail.outbox.clear()
        enviar_promocion(verano.pk, fecha=FEBRERO)

        assert EnlaceReserva.objects.count() == 6
        nuevos = {enlace_de(correo)[1] for correo in mail.outbox}
        assert len(nuevos) == 3 and not nuevos & set(codigos.values())

    def test_sin_clientes_activos_no_se_envia_nada(self, verano, gerente, anuncios):
        """[CP-902]"""
        Cliente.crear("Ana", "Gómez", "28111222", "ana.gomez@correo.com", "3814111222").dar_baja()

        enviar_promocion(verano.pk, fecha=FEBRERO)

        assert mail.outbox == []
        assert not EnlaceReserva.objects.exists()
        assert anuncios == []

    def test_un_descuento_que_ya_no_se_aplica_no_se_notifica(
        self, verano, datos_paquete, clientes, anuncios
    ):
        """[CP-903]"""
        latex = crear_expirable(datos_paquete, "60", [(Decimal("60"), date(2026, 12, 30))])
        tornillos = verano.productos.first()
        with patch("apps.clientes.servicios.notificar_promocion"):
            viejo = DescPorPlazo.crear([tornillos], "Viejo", 5, 1, 1, 31, 12)
            viejo.dar_baja()
            verano.desactivar()

        enviar_promocion(verano.pk, fecha=FEBRERO)
        enviar_promocion(latex.pk, fecha=NOVIEMBRE)
        enviar_promocion(viejo.pk, fecha=FEBRERO)

        assert mail.outbox == []
        assert not EnlaceReserva.objects.exists()
        assert anuncios == []


# ############################################################################
# 7. ANUNCIOS Y FALLAS — CU-112, CU-117, RNF-06, RNF-10, D-461 a D-463
# ############################################################################


def ordenados(anuncios):
    return sorted(anuncios, key=lambda anuncio: anuncio["operacion"])


SIN_NOTIFICAR = {
    "usuario": None,
    "operacion": "Clientes sin notificar",
    "detalle": '"Verano": Laura Fernández (laura.fernandez@correo.com)',
    "exito": True,
    "error": None,
    "solo_gerente": True,
}
DOS_DE_TRES = {
    "usuario": None,
    "operacion": "Notificación de promoción",
    "detalle": '2 de 3 clientes notificados de "Verano"',
    "exito": True,
    "error": None,
}


class TestAnunciosYFallas:
    def test_anuncio_del_envio(self, verano, clientes, gerente, anuncios):
        """[CP-904]"""
        enviar_promocion(verano.pk, fecha=FEBRERO)

        assert anuncios == [
            {
                "usuario": None,
                "operacion": "Notificación de promoción",
                "detalle": '3 de 3 clientes notificados de "Verano"',
                "exito": True,
                "error": None,
            }
        ]
        assert correos_a("gerente@gama.com") == []

    def test_falla_del_envio_a_un_cliente(
        self, verano, clientes, gerente, anuncios, envio_que_falla
    ):
        """[CP-905]"""
        envio_que_falla.add("laura.fernandez@correo.com")

        enviar_promocion(verano.pk, fecha=FEBRERO)

        assert len(correos_a("carlos.benitez@correo.com")) == 1
        assert len(correos_a("diego.romero@correo.com")) == 1
        laura = EnlaceReserva.objects.get(cliente__nombre_cliente="Laura")
        assert laura.enviado is False
        assert EnlaceReserva.objects.filter(enviado=True).count() == 2
        [aviso] = correos_a("gerente@gama.com")
        assert aviso.subject == "Clientes sin notificar: Verano"
        assert aviso.body.strip() == CUERPO_GERENTE
        assert ordenados(anuncios) == [SIN_NOTIFICAR, DOS_DE_TRES]

    @pytest.mark.parametrize("caso", ["falla_el_correo_al_gerente", "sin_gerente"])
    def test_falla_del_correo_al_gerente(
        self, request, verano, clientes, anuncios, envio_que_falla, caso
    ):
        """[CP-906]"""
        envio_que_falla.add("laura.fernandez@correo.com")
        if caso == "falla_el_correo_al_gerente":
            request.getfixturevalue("gerente")
            envio_que_falla.add("gerente@gama.com")

        enviar_promocion(verano.pk, fecha=FEBRERO)

        assert len(correos_a("carlos.benitez@correo.com")) == 1
        assert len(correos_a("diego.romero@correo.com")) == 1
        assert ordenados(anuncios) == [SIN_NOTIFICAR, DOS_DE_TRES]


# ############################################################################
# 8. EL ENLACE EN LA BASE — modelo relacional, D-459
# ############################################################################


class TestEnlaceEnLaBase:
    def test_el_codigo_del_enlace_es_unico_en_la_base(self, verano, carlos):
        """[CP-907]"""
        datos = {
            "cliente": carlos,
            "descuento": verano,
            "codigo_enlace": huella("codigo-de-prueba"),
            "fecha_hora_envio": timezone.now(),
            "enviado": True,
        }
        EnlaceReserva.objects.create(**datos)

        with pytest.raises(IntegrityError), transaction.atomic():
            EnlaceReserva.objects.create(**datos)


# ############################################################################
# 21. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-112, D-950
# ############################################################################


class TestRecorridoCompletoDeLaNotificacion:
    @freeze_time("2026-02-15 13:00:00")
    def test_recorrido_completo_de_la_notificacion_de_una_promocion(
        self, client, datos_paquete, carlos, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1708]"""
        Cliente.crear("Laura", "Fernández", "33210987", "laura.fernandez@correo.com", "3758465522")
        Cliente.crear("Ana", "Gómez", "28111222", "ana.gomez@correo.com", "3814111222").dar_baja()
        tornillos = ProductoEmpaquetado.crear(**datos_paquete)
        empleada = crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleada@gama.com")
        client.force_login(empleada)

        # 1. El alta de Verano por la pantalla: entra en vigencia y se notifica.
        with django_capture_on_commit_callbacks(execute=True):
            client.post(
                reverse("descuentos:aplicar_plazo"),
                {
                    "nombre_desc": "Verano",
                    "porcentaje_desc": "20",
                    "fecha_inicio": "01/01",
                    "fecha_finalizacion": "31/03",
                    "productos": [tornillos.pk],
                },
                HTTP_HX_REQUEST="true",
            )
        assert sorted(correo.to[0] for correo in mail.outbox) == [
            "carlos.benitez@correo.com",
            "laura.fernandez@correo.com",
        ]
        for correo in mail.outbox:
            assert "Verano" in correo.subject
            for dato in ("Caja de tornillos 6x40", "$2.240,00", "$1.792,00", "31/03/2026"):
                assert dato in correo.body, dato
        enlaces = EnlaceReserva.objects.all()
        assert sorted(e.cliente.correo_cliente for e in enlaces) == [
            "carlos.benitez@correo.com",
            "laura.fernandez@correo.com",
        ]
        assert all(e.enviado and e.fecha_hora_uso is None for e in enlaces)
        assert [(a["operacion"], a["exito"]) for a in anuncios if a["usuario"] is None] == [
            ("Notificación de promoción", True)
        ]

        # 2. El enlace del correo de Carlos abre la página de la reserva.
        [correo] = correos_a("carlos.benitez@correo.com")
        _, codigo = enlace_de(correo)
        client.logout()
        pagina = client.get(reverse("clientes:reservar", args=[codigo]))
        assert pagina.status_code == 200
        assert "Caja de tornillos 6x40" in pagina.content.decode()
