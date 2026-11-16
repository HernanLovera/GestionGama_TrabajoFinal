"""
Pruebas del catálogo en las ventanas de alta y modificación de proveedores
(CU-27, CU-28, CU-29) — Gestión Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX con el archivo), y verifica
lo que recibe el usuario, lo que queda en la base y en la carpeta de los
archivos, los correos y lo que se anuncia.

Fuentes: CU-27, CU-28 (paso 2, excepción 4a), CU-29 (excepción 4a), CO-32,
CO-34, RF-08, RF-09 y las decisiones del autor D-825 a D-842.

Los archivos se arman en la prueba y se guardan en una carpeta temporal, no en
media/ (D-840). Las operaciones las hace el gerente (D-822).
"""

import html
import logging
import re
from contextlib import contextmanager
from smtplib import SMTPException
from unittest.mock import patch

import pytest
from django.core import mail, signing
from django.core.mail.backends.base import BaseEmailBackend
from django.db import DatabaseError
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.proveedores.forms import SAL_DEL_TEMPORAL
from apps.proveedores.models import ArchivoExcel, CatalogoPrecios, Proveedor
from apps.proveedores.tasks import enviar_correo_de_rechazo
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .catalogos import TRES_PRODUCTOS, archivo, xlsx

URL_PROVEEDORES = "proveedores:proveedores"
URL_AGREGAR = "proveedores:agregar_proveedor"
URL_CONFIRMAR_ALTA = "proveedores:confirmar_agregar_proveedor"
URL_VOLVER_ALTA = "proveedores:volver_agregar_proveedor"
URL_APLICAR_ALTA = "proveedores:aplicar_agregar_proveedor"
URL_EDITAR = "proveedores:editar_proveedor"
URL_CONFIRMAR_EDICION = "proveedores:confirmar_editar_proveedor"
URL_APLICAR_EDICION = "proveedores:aplicar_editar_proveedor"

PEDIDOS_PENDIENTES = "apps.proveedores.models.pedidos_pendientes_del_proveedor"

DATOS = {
    "nombre_proveedor": "Distribuidora Pérez S.R.L.",
    "correo_proveedor": "ventas@perez.com.ar",
    "direccion_proveedor": "Av. San Martín 1234, Salta",
    "telefono_proveedor": "3874123456",
}
NO_DISPONIBLE = "el archivo del catálogo ya no está disponible: vuelva a elegirlo."


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, nombre, *args):
    return cliente.get(reverse(nombre, args=args), HTTP_HX_REQUEST="true")


def enviar(cliente, nombre, datos, *args):
    """Envía la ventana, con el archivo si lo hay (como multipart, igual que el navegador)."""
    return cliente.post(reverse(nombre, args=args), datos, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def errores(respuesta):
    return respuesta.context["form"].errors


def ocultos(respuesta):
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)">', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados[nombre] = html.unescape(valor)
    return encontrados


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


class EnvioQueFalla(BaseEmailBackend):
    """Un envío de correos que siempre falla, como un servidor que no responde."""

    def send_messages(self, email_messages):
        raise SMTPException("el servidor de correo no responde")


def temporales(media):
    """Los archivos que hay en la carpeta de los temporales."""
    carpeta = media / "temporales"
    return sorted(p.name for p in carpeta.iterdir()) if carpeta.exists() else []


def codigos(proveedor):
    catalogo = CatalogoPrecios.objects.filter(proveedor=proveedor).first()
    return sorted(catalogo.items.values_list("cod_producto", flat=True)) if catalogo else None


@contextmanager
def sin_pedidos():
    with patch(PEDIDOS_PENDIENTES, return_value=[]):
        yield


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    """Los archivos que se guardan van a una carpeta temporal de la prueba (D-840)."""
    settings.MEDIA_ROOT = str(tmp_path)
    return tmp_path


@pytest.fixture
def gerente(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Ricardo",
        apellido_usuario="Lovera",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def empleado(db):
    """Un usuario activo con el rol Empleado."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, gerente):
    client.force_login(gerente)
    mail.outbox.clear()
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
def perez(db):
    return Proveedor.crear(
        "Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "Av. San Martín 1234, Salta", ""
    )


@pytest.fixture
def con_catalogo(perez):
    """Pérez, con su catálogo lista_perez.xlsx subido el 10/11/2026 a las 9."""
    with freeze_time("2026-11-10 12:00"):
        perez.cargar_catalogo(xlsx(TRES_PRODUCTOS))
    return perez


# ############################################################################
# 11. EL CAMPO DEL CATÁLOGO — CU-28 paso 2, CU-29, D-838
# ############################################################################


class TestElCampoDelCatalogo:
    def test_el_campo_en_el_alta(self, cliente):
        """[CP-1504]"""
        respuesta = pedir(cliente, URL_AGREGAR)

        contenido = pagina(respuesta)
        visible = texto(respuesta)
        assert "catálogo del proveedor (opcional)" in visible
        assert "arrastre el archivo aquí o haga clic para seleccionarlo" in visible
        assert "solo .xlsx o .csv · máximo 5 mb" in visible
        campo = re.search(r'<input\b[^>]*type="file"[^>]*>', contenido).group(0)
        assert 'name="archivo_excel"' in campo
        assert 'accept=".xlsx,.csv"' in campo
        assert "multiple" not in campo
        assert re.search(r'<form\b[^>]*hx-encoding="multipart/form-data"', contenido)
        # El catálogo es un solo campo, el del archivo; la referencia al temporal no se ve.
        assert contenido.count('name="archivo_excel"') == 1
        assert 'name="catalogo_temporal"' not in contenido

    def test_el_catalogo_actual_en_la_modificacion(self, cliente, con_catalogo, db):
        """[CP-1505]"""
        sin_catalogo = Proveedor.crear("López Herramientas", "contacto@lopez.com", "", "")

        con = texto(pedir(cliente, URL_EDITAR, con_catalogo.pk))
        sin = texto(pedir(cliente, URL_EDITAR, sin_catalogo.pk))

        assert "catálogo del proveedor (opcional)" in con
        assert "catálogo actual: lista_perez.xlsx, subido el 10/11/2026 a las 09:00" in con
        assert "sin catálogo" in sin

        # Con otro catálogo subido después, se muestra el más reciente.
        with freeze_time("2026-11-12 12:00"):
            con_catalogo.cargar_catalogo(
                xlsx([("TOR001", "Caja", 990)], nombre="lista_noviembre.xlsx")
            )
        con = texto(pedir(cliente, URL_EDITAR, con_catalogo.pk))
        assert "catálogo actual: lista_noviembre.xlsx, subido el 12/11/2026 a las 09:00" in con


# ############################################################################
# 12. EL ALTA CON EL CATÁLOGO — CU-27, CU-28, CO-32, D-830 a D-839
# ############################################################################


class TestAltaConElCatalogo:
    def test_aceptar_guarda_el_temporal_y_muestra_el_resumen(self, cliente, media, anuncios):
        """[CP-1506]"""
        respuesta = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(TRES_PRODUCTOS))
        )

        contenido = texto(respuesta)
        assert "está seguro de que quiere dar de alta al proveedor" in contenido
        assert "catálogo lista_perez.xlsx: 3 productos (3 nuevos)." in contenido
        assert len(temporales(media)) == 1
        assert ocultos(respuesta)["catalogo_temporal"]
        assert not Proveedor.objects.exists()
        assert anuncios == []

    def test_el_resumen_en_singular(self, cliente):
        """[CP-1506] paso 2"""
        respuesta = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx([("TOR001", "Caja", 950)]))
        )

        assert "catálogo lista_perez.xlsx: 1 producto (1 nuevo)." in texto(respuesta)

    def test_aceptar_la_confirmacion_registra_con_el_catalogo(
        self, cliente, gerente, media, anuncios
    ):
        """[CP-1507]"""
        confirmacion = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(TRES_PRODUCTOS))
        )

        respuesta = enviar(cliente, URL_APLICAR_ALTA, ocultos(confirmacion))

        assert recarga(respuesta)
        proveedor = Proveedor.objects.get()
        assert codigos(proveedor) == ["CEM001", "TOR001", "TOR002"]
        guardado = ArchivoExcel.objects.get()
        assert guardado.nombre_archivo == "lista_perez.xlsx"
        assert (media / guardado.archivo.name).exists()
        assert temporales(media) == []
        assert sorted((a["operacion"], a["detalle"], a["usuario"]) for a in anuncios) == [
            (
                "Actualización de catálogo",
                "Distribuidora Pérez S.R.L.: 3 nuevos (CEM001, TOR001, TOR002)",
                gerente,
            ),
            ("Alta de proveedor", "Distribuidora Pérez S.R.L.", gerente),
        ]
        assert 'proveedor "distribuidora pérez s.r.l." registrado con éxito.' in texto(
            cliente.get(reverse(URL_PROVEEDORES))
        )

    @pytest.mark.parametrize(
        "archivo_catalogo, mensajes",
        [
            (
                xlsx(TRES_PRODUCTOS, encabezados=("Codigo", "Nombre", "Costo")),
                ["El catálogo tiene 1 problema:", "Falta la columna del precio."],
            ),
            (archivo(b"basura", "lista.docx"), ["El archivo debe ser .xlsx o .csv."]),
            (archivo(b"basura", "lista.xlsx"), ["No se pudo leer el archivo."]),
        ],
        ids=["sin_la_columna_del_precio", "formato", "ilegible"],
    )
    def test_un_catalogo_rechazado_en_el_alta(
        self, cliente, media, anuncios, archivo_catalogo, mensajes
    ):
        """[CP-1508]"""
        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=archivo_catalogo))

        assert errores(respuesta) == {"archivo_excel": mensajes}
        assert "está seguro" not in texto(respuesta)
        assert temporales(media) == []
        assert not Proveedor.objects.exists()
        # En el alta, el rechazo se informa solo en la ventana (D-842).
        assert anuncios == []
        assert mail.outbox == []

    def test_solo_un_archivo(self, cliente, media, anuncios):
        """[CP-1509]"""
        respuesta = enviar(
            cliente,
            URL_CONFIRMAR_ALTA,
            dict(
                DATOS, archivo_excel=[xlsx(TRES_PRODUCTOS), xlsx(TRES_PRODUCTOS, nombre="b.xlsx")]
            ),
        )

        assert errores(respuesta) == {"archivo_excel": ["Solo se puede subir un archivo."]}
        assert temporales(media) == []
        assert anuncios == []
        assert mail.outbox == []

    def test_otro_dato_invalido_con_un_catalogo_valido(self, cliente, media, anuncios):
        """[CP-1510]"""
        datos = dict(DATOS, nombre_proveedor="", archivo_excel=xlsx(TRES_PRODUCTOS))

        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, datos)

        assert set(errores(respuesta)) == {"nombre_proveedor"}
        assert temporales(media) == []
        assert anuncios == []
        assert mail.outbox == []

    def test_cancelar_borra_el_temporal(self, cliente, media):
        """[CP-1511]"""
        confirmacion = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(TRES_PRODUCTOS))
        )

        respuesta = enviar(cliente, URL_VOLVER_ALTA, ocultos(confirmacion))

        assert temporales(media) == []
        form = respuesta.context["form"]
        assert not form.errors
        assert form["nombre_proveedor"].value() == "Distribuidora Pérez S.R.L."
        assert not Proveedor.objects.exists()

    def test_cancelar_con_una_referencia_que_ya_no_sirve(self, cliente):
        """[CP-1511] paso 2"""
        confirmacion = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(TRES_PRODUCTOS))
        )
        datos = ocultos(confirmacion)
        alterada = dict(datos, catalogo_temporal=datos["catalogo_temporal"][:-1] + "x")

        respuesta = enviar(cliente, URL_VOLVER_ALTA, alterada)

        # El archivo hay que volver a elegirlo igual: no se informa un error.
        form = respuesta.context["form"]
        assert not form.errors
        assert form["nombre_proveedor"].value() == "Distribuidora Pérez S.R.L."

    def test_una_referencia_firmada_fuera_de_la_carpeta(self, cliente, media, anuncios):
        """[CP-1512] paso 5"""
        catalogos = media / "catalogos"
        catalogos.mkdir()
        guardado = catalogos / "lista_perez.xlsx"
        guardado.write_bytes(xlsx(TRES_PRODUCTOS).read())
        # Una referencia con la firma correcta, pero que apunta afuera de los temporales.
        referencia = signing.dumps(
            {"temporal": "../catalogos/lista_perez.xlsx", "original": "lista_perez.xlsx"},
            salt=SAL_DEL_TEMPORAL,
        )

        respuesta = enviar(cliente, URL_APLICAR_ALTA, dict(DATOS, catalogo_temporal=referencia))

        assert not recarga(respuesta)
        assert NO_DISPONIBLE in texto(respuesta)
        assert not Proveedor.objects.exists()
        assert guardado.exists()
        assert anuncios == []

    def test_una_referencia_alterada_vencida_o_sin_el_archivo(
        self, cliente, gerente, media, anuncios
    ):
        """[CP-1512]"""
        # La sesión vence a las 2 horas sin uso: en cada momento se vuelve a iniciar.
        with freeze_time("2026-11-14 10:00"):
            confirmacion = enviar(
                cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(TRES_PRODUCTOS))
            )
        datos = ocultos(confirmacion)
        alterada = dict(datos, catalogo_temporal=datos["catalogo_temporal"][:-1] + "x")

        respuestas = []
        with freeze_time("2026-11-14 14:59"):
            cliente.force_login(gerente)
            respuestas.append(enviar(cliente, URL_APLICAR_ALTA, alterada))
        with freeze_time("2026-11-14 15:01"):  # más de 5 horas después
            cliente.force_login(gerente)
            respuestas.append(enviar(cliente, URL_APLICAR_ALTA, datos))
        for temporal in (media / "temporales").iterdir():
            temporal.unlink()
        with freeze_time("2026-11-14 14:59"):
            cliente.force_login(gerente)
            respuestas.append(enviar(cliente, URL_APLICAR_ALTA, datos))

        for numero, respuesta in enumerate(respuestas):
            assert not recarga(respuesta), numero
            assert NO_DISPONIBLE in texto(respuesta), numero
        assert not Proveedor.objects.exists()
        assert anuncios == []

    def test_dentro_de_las_cinco_horas(self, cliente, gerente):
        """[CP-1512] paso 4"""
        with freeze_time("2026-11-14 10:00"):
            confirmacion = enviar(
                cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(TRES_PRODUCTOS))
            )
        with freeze_time("2026-11-14 14:59"):
            cliente.force_login(gerente)
            respuesta = enviar(cliente, URL_APLICAR_ALTA, ocultos(confirmacion))

        assert recarga(respuesta)
        assert codigos(Proveedor.objects.get()) == ["CEM001", "TOR001", "TOR002"]

    def test_falla_inesperada_no_registra_nada(self, cliente, anuncios):
        """[CP-1513]"""
        confirmacion = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(TRES_PRODUCTOS))
        )

        with patch.object(ArchivoExcel, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_APLICAR_ALTA, ocultos(confirmacion))

        assert recarga(respuesta)
        assert not Proveedor.objects.exists()
        assert not CatalogoPrecios.objects.exists()
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [("Alta de proveedor", False)]
        assert "no se pudo registrar el proveedor." in texto(cliente.get(reverse(URL_PROVEEDORES)))


# ############################################################################
# 13. LA MODIFICACIÓN CON EL CATÁLOGO — CU-27, CU-29, CO-34, D-830 a D-839
# ############################################################################


class TestModificacionConElCatalogo:
    def datos(self, proveedor, **cambios):
        datos = {
            "nombre_proveedor": proveedor.nombre_proveedor,
            "direccion_proveedor": proveedor.direccion_proveedor,
            "telefono_proveedor": proveedor.telefono_proveedor,
        }
        datos.update(cambios)
        return datos

    def test_un_catalogo_nuevo(self, cliente, gerente, con_catalogo, media, anuncios):
        """[CP-1514]"""
        nuevo = xlsx(
            [
                ("TOR001", "Caja de tornillos 6x40", 990),
                ("CEM001", "Bolsa de cemento 25 kg", 8200),
                ("TOR003", "Caja de tornillos 10x80", 1500),
                ("TOR004", "Caja de tornillos 12x100", 1800),
            ],
            nombre="lista_diciembre.xlsx",
        )

        confirmacion = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            self.datos(con_catalogo, archivo_excel=nuevo),
            con_catalogo.pk,
        )
        assert (
            "catálogo lista_diciembre.xlsx: 4 productos (2 nuevos, 1 con el precio cambiado, "
            "1 que ya no está)." in texto(confirmacion)
        )
        respuesta = enviar(cliente, URL_APLICAR_EDICION, ocultos(confirmacion), con_catalogo.pk)

        assert recarga(respuesta)
        assert codigos(con_catalogo) == ["CEM001", "TOR001", "TOR003", "TOR004"]
        assert temporales(media) == []
        assert sorted((a["operacion"], a["usuario"]) for a in anuncios) == [
            ("Actualización de catálogo", gerente),
            ("Modificación de proveedor", gerente),
        ]
        lista = texto(cliente.get(reverse(URL_PROVEEDORES)))
        assert 'proveedor "distribuidora pérez s.r.l." modificado con éxito.' in lista
        assert "el catálogo no tiene cambios." not in lista

    def test_el_mismo_catalogo(self, cliente, con_catalogo, anuncios):
        """[CP-1515]"""
        mismo = xlsx(TRES_PRODUCTOS, nombre="otra_copia.xlsx")

        confirmacion = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            self.datos(con_catalogo, nombre_proveedor="Pérez Mayorista", archivo_excel=mismo),
            con_catalogo.pk,
        )
        assert "catálogo otra_copia.xlsx: no tiene cambios." in texto(confirmacion)
        respuesta = enviar(cliente, URL_APLICAR_EDICION, ocultos(confirmacion), con_catalogo.pk)

        assert recarga(respuesta)
        con_catalogo.refresh_from_db()
        assert con_catalogo.nombre_proveedor == "Pérez Mayorista"
        assert ArchivoExcel.objects.count() == 1
        assert [a["operacion"] for a in anuncios] == ["Modificación de proveedor"]
        lista = texto(cliente.get(reverse(URL_PROVEEDORES)))
        assert 'proveedor "pérez mayorista" modificado con éxito.' in lista
        assert "el catálogo no tiene cambios." in lista

    def test_un_catalogo_rechazado_en_la_modificacion_se_avisa_al_gerente(
        self, empleado, cliente, gerente, con_catalogo, media, anuncios
    ):
        """[CP-1517] paso 1"""
        # El empleado activo se registra antes que el gerente: el correo es solo para el gerente.
        invalido = xlsx(TRES_PRODUCTOS, encabezados=("Codigo", "Nombre", "Costo"))
        antes = codigos(con_catalogo)

        respuesta = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            self.datos(con_catalogo, nombre_proveedor="Pérez Mayorista", archivo_excel=invalido),
            con_catalogo.pk,
        )

        assert errores(respuesta) == {
            "archivo_excel": ["El catálogo tiene 1 problema:", "Falta la columna del precio."]
        }
        assert "está seguro" not in texto(respuesta)
        assert temporales(media) == []
        assert codigos(con_catalogo) == antes
        # El proveedor se nombra con su nombre actual, no con el escrito.
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Catálogo rechazado",
                "detalle": (
                    "Distribuidora Pérez S.R.L. (lista_perez.xlsx): El catálogo tiene 1 "
                    "problema: Falta la columna del precio."
                ),
                "exito": True,
                "error": None,
                "solo_gerente": True,
            }
        ]
        assert len(mail.outbox) == 1
        correo = mail.outbox[0]
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Catálogo rechazado: Distribuidora Pérez S.R.L."
        assert correo.body.strip() == (
            "No se pudo analizar el catálogo lista_perez.xlsx del proveedor "
            "Distribuidora Pérez S.R.L.:\n\n"
            "El catálogo tiene 1 problema:\n"
            "- Falta la columna del precio.\n\n"
            "-Gama"
        )

    @pytest.mark.parametrize(
        "nombre, mensaje",
        [
            ("lista.docx", "El archivo debe ser .xlsx o .csv."),
            ("lista.xlsx", "No se pudo leer el archivo."),
        ],
        ids=["formato", "ilegible"],
    )
    def test_otro_formato_o_un_archivo_ilegible_en_la_modificacion(
        self, cliente, con_catalogo, anuncios, nombre, mensaje
    ):
        """[CP-1517] pasos 2 y 3"""
        respuesta = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            self.datos(con_catalogo, archivo_excel=archivo(b"basura", nombre)),
            con_catalogo.pk,
        )

        assert errores(respuesta) == {"archivo_excel": [mensaje]}
        assert [a["operacion"] for a in anuncios] == ["Catálogo rechazado"]
        assert len(mail.outbox) == 1

    def test_el_correo_sin_un_gerente_activo(self, empleado, caplog):
        """[CP-1517] paso 4"""
        mail.outbox.clear()

        enviar_correo_de_rechazo(
            "Distribuidora Pérez S.R.L.", "lista_perez.xlsx", ["No se pudo leer el archivo."]
        )

        assert mail.outbox == []
        # No hubo un envío que fallara: el log no registra ningún error.
        assert [r for r in caplog.records if r.levelno >= logging.ERROR] == []

    def test_el_correo_cuando_falla_el_envio(self, gerente, settings):
        """[CP-1517] paso 5"""
        settings.EMAIL_BACKEND = f"{__name__}.EnvioQueFalla"

        # La tarea termina sin error: el aviso del sistema ya se hizo.
        enviar_correo_de_rechazo(
            "Distribuidora Pérez S.R.L.", "lista_perez.xlsx", ["No se pudo leer el archivo."]
        )

    def test_sin_archivo_el_catalogo_no_cambia(self, cliente, con_catalogo):
        """[CP-1516]"""
        confirmacion = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            self.datos(con_catalogo, nombre_proveedor="Pérez Mayorista"),
            con_catalogo.pk,
        )

        assert "catalogo_temporal" not in ocultos(confirmacion)
        respuesta = enviar(cliente, URL_APLICAR_EDICION, ocultos(confirmacion), con_catalogo.pk)
        assert recarga(respuesta)
        assert codigos(con_catalogo) == ["CEM001", "TOR001", "TOR002"]
        assert ArchivoExcel.objects.count() == 1
