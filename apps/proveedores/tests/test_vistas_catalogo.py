"""
Pruebas del catálogo en las ventanas de alta y modificación de proveedores
(CU-27, CU-28, CU-29) — Gestión Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX con el archivo), y verifica
lo que recibe el usuario, lo que queda en la base y en la carpeta de los
archivos, los correos y lo que se anuncia.

Fuentes: CU-27, CU-28 (paso 2, excepción 4a), CU-29 (excepción 4a), CO-32,
CO-34, RF-08, RF-09 y las decisiones del autor D-825 a D-842. Las secciones 36
a 40: la ventana para elegir las columnas del catálogo y las observaciones en
la confirmación (D-963 a D-967).

Los archivos se arman en la prueba y se guardan en una carpeta temporal, no en
media/ (D-840). Las operaciones las hace el gerente (D-822).
"""

import html
import logging
import re
from contextlib import contextmanager
from decimal import Decimal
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
    return sorted(catalogo.items.values_list("cod_prod_prov", flat=True)) if catalogo else None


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
def avisos():
    """Todos los anuncios, también los de las observaciones del catálogo."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def anuncios(avisos):
    """
    Los anuncios sin los de las observaciones del catálogo (D-952): en estas
    pruebas el inventario no tiene los productos del catálogo, así que se
    avisarían siempre; las observaciones se prueban en su propia sección.
    """

    class SinObservaciones(list):
        def _filtrados(self):
            return [a for a in avisos if a["operacion"] != "Catálogo con observaciones"]

        def __iter__(self):
            return iter(self._filtrados())

        def __len__(self):
            return len(self._filtrados())

        def __getitem__(self, indice):
            return self._filtrados()[indice]

        def __eq__(self, otro):
            return self._filtrados() == otro

        def __repr__(self):
            return repr(self._filtrados())

    return SinObservaciones()


@pytest.fixture
def perez(db):
    return Proveedor.crear(
        "Distribuidora Pérez S.R.L.", "ventas@perez.com.ar", "Av. San Martín 1234, Salta", ""
    )


@pytest.fixture(autouse=True)
def inventario(productos_de_los_catalogos):
    """Los productos de los catálogos, en el inventario (D-952)."""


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
                xlsx(
                    [TRES_PRODUCTOS[0], ("TOR002", "Caja de tornillos 8x60", -5), TRES_PRODUCTOS[2]]
                ),
                ["El catálogo tiene 1 problema:", "Fila 3: el precio no puede ser negativo."],
            ),
            (archivo(b"basura", "lista.docx"), ["El archivo debe ser .xlsx o .csv."]),
            (archivo(b"basura", "lista.xlsx"), ["No se pudo leer el archivo."]),
        ],
        ids=["precio_negativo", "formato", "ilegible"],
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
            "catálogo lista_diciembre.xlsx: 4 productos (2 nuevos, 1 con el precio cambiado)."
            in texto(confirmacion)
        )
        respuesta = enviar(cliente, URL_APLICAR_EDICION, ocultos(confirmacion), con_catalogo.pk)

        assert recarga(respuesta)
        # TOR002 no vino: se conserva (D-952).
        assert codigos(con_catalogo) == ["CEM001", "TOR001", "TOR002", "TOR003", "TOR004"]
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
        invalido = xlsx(
            [TRES_PRODUCTOS[0], ("TOR002", "Caja de tornillos 8x60", -5), TRES_PRODUCTOS[2]]
        )
        antes = codigos(con_catalogo)

        respuesta = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            self.datos(con_catalogo, nombre_proveedor="Pérez Mayorista", archivo_excel=invalido),
            con_catalogo.pk,
        )

        assert errores(respuesta) == {
            "archivo_excel": [
                "El catálogo tiene 1 problema:",
                "Fila 3: el precio no puede ser negativo.",
            ]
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
                    "problema: Fila 3: el precio no puede ser negativo."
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
            "- Fila 3: el precio no puede ser negativo.\n\n"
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


# ############################################################################
# 36 a 40. ELEGIR LAS COLUMNAS DEL CATÁLOGO Y LAS OBSERVACIONES EN LA
#          CONFIRMACIÓN — CU-27 excepción 2, CU-28, CU-29 excepción 4a,
#          D-963 a D-967
# ############################################################################

URL_COLUMNAS_ALTA = "proveedores:columnas_agregar_proveedor"
URL_COLUMNAS_EDICION = "proveedores:columnas_editar_proveedor"
URL_VOLVER_EDICION = "proveedores:volver_editar_proveedor"
URL_VER_CATALOGO = "proveedores:ver_catalogo"

AVISO_COLUMNAS = (
    "no se han podido encontrar todas las columnas necesarias para procesar el catálogo. "
    "por favor, selecciónelas manualmente."
)
# El archivo de ejemplo: las columnas de la imagen del autor (Cód. proveedor no
# es un título que el sistema reconozca; Nombre y Precio, sí) y artículos del
# catálogo de ferretería, con los códigos del proveedor.
TITULOS_DE_EJEMPLO = ("Marca", "Nombre", "Cód. proveedor", None, "Precio")
DE_FERRETERIA = [
    ("Bahco", "Destornillador Phillips Mango ergonómico PH3", "BH-2025", None, 3450),
    ("Stanley", "Destornillador Phillips Aislado 1000V PH1", "ST-1027", None, 4110),
    ("Bahco", "Llave combinada Acabado espejo 10mm", "BH-4072", None, 4410),
]
DOS_MAS = [
    ("Bremen", "Destornillador Phillips Mango ergonómico PH0", "BR-2026", None, 3500),
    ("Bahco", "Llave combinada Acabado espejo 17mm", "BH-4073", None, 5750),
]
CON_PRECIO_NEGATIVO = [
    DE_FERRETERIA[0],
    ("Stanley", "Destornillador Phillips Aislado 1000V PH1", "ST-1027", None, -5),
    DE_FERRETERIA[2],
]
OPCIONES = ["—", "1 - Marca", "2 - Nombre", "3 - Cód. proveedor", "4 - Columna 4", "5 - Precio"]
SIN_CODIGO_DEL_SISTEMA = "sin código del sistema, ningún producto activo con ese nombre."


def ejemplo(filas=DE_FERRETERIA):
    return xlsx(filas, encabezados=TITULOS_DE_EJEMPLO)


def es_la_ventana_de_las_columnas(respuesta):
    contenido = texto(respuesta)
    return AVISO_COLUMNAS in contenido and "está seguro" not in contenido


def encabezados(respuesta):
    """Los encabezados de la tabla de la ventana: número y título de cada columna."""
    return [
        re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", celda))).strip()
        for celda in re.findall(r"<th\b[^>]*>(.*?)</th>", respuesta.content.decode(), re.S)
    ]


def filas_de_la_tabla(respuesta):
    """Las celdas de cada fila del cuerpo de la tabla de la ventana."""
    cuerpo = re.search(r"<tbody\b.*?</tbody>", respuesta.content.decode(), re.S).group(0)
    return [
        [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", celda))).strip()
            for celda in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S)
        ]
        for fila in re.findall(r"<tr\b.*?</tr>", cuerpo, re.S)
    ]


def desplegable(respuesta, nombre):
    """Las opciones del desplegable (texto) y el valor elegido."""
    select = re.search(
        rf'<select\b[^>]*name="{nombre}"[^>]*>(.*?)</select>', respuesta.content.decode(), re.S
    ).group(1)
    opciones = re.findall(r"<option\b([^>]*)>(.*?)</option>", select, re.S)
    textos = [html.unescape(t).strip() for _, t in opciones]
    elegidas = [
        re.search(r'value="([^"]*)"', atributos).group(1)
        for atributos, _ in opciones
        if re.search(r"\bselected\b", atributos)
    ]
    return textos, (elegidas[0] if elegidas else None)


def elegir(cliente, ventana, url, *args, codigo="3", nombre="2", precio="5", **cambios):
    """ "Aceptar" de la ventana de las columnas, con lo que lleva oculto y lo elegido."""
    datos = dict(
        ocultos(ventana), columna_codigo=codigo, columna_nombre=nombre, columna_precio=precio
    )
    datos.update(cambios)
    return enviar(cliente, url, datos, *args)


def del_catalogo(proveedor):
    """El catálogo del proveedor: [(código del proveedor, nombre, precio)], por código."""
    catalogo = CatalogoPrecios.objects.get(proveedor=proveedor)
    return list(
        catalogo.items.order_by("cod_prod_prov").values_list(
            "cod_prod_prov", "nombre_producto", "precio_compra"
        )
    )


def datos_de_la_modificacion(proveedor, **cambios):
    datos = {
        "nombre_proveedor": proveedor.nombre_proveedor,
        "direccion_proveedor": proveedor.direccion_proveedor,
        "telefono_proveedor": proveedor.telefono_proveedor,
    }
    datos.update(cambios)
    return datos


# ---------------------------------------------------------------------------- 36. la ventana


class TestLaVentanaDeLasColumnas:
    def test_la_ventana_en_el_alta(self, cliente, media, anuncios):
        """[CP-1754]"""
        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))

        assert es_la_ventana_de_las_columnas(respuesta)
        assert encabezados(respuesta) == [
            "1 Marca",
            "2 Nombre",
            "3 Cód. proveedor",
            "4 Columna 4",
            "5 Precio",
        ]
        assert filas_de_la_tabla(respuesta) == [
            ["Bahco", "Destornillador Phillips Mango ergonómico PH3", "BH-2025", "—", "3450"],
            ["Stanley", "Destornillador Phillips Aislado 1000V PH1", "ST-1027", "—", "4110"],
            ["Bahco", "Llave combinada Acabado espejo 10mm", "BH-4072", "—", "4410"],
        ]
        assert desplegable(respuesta, "columna_codigo") == (OPCIONES, "")
        assert desplegable(respuesta, "columna_nombre") == (OPCIONES, "2")
        assert desplegable(respuesta, "columna_precio") == (OPCIONES, "5")
        contenido = pagina(respuesta)
        assert re.search(r"<button[^>]*>\s*aceptar\s*</button>", contenido)
        assert re.search(r"<button[^>]*>\s*cancelar\s*</button>", contenido)
        llevados = ocultos(respuesta)
        assert {campo: llevados[campo] for campo in DATOS} == DATOS
        assert llevados["catalogo_temporal"]
        assert len(temporales(media)) == 1
        assert not Proveedor.objects.exists()
        assert anuncios == []
        assert mail.outbox == []

    def test_solo_las_tres_primeras_filas(self, cliente):
        """[CP-1755]"""
        respuesta = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo(DE_FERRETERIA + DOS_MAS))
        )

        assert [fila[2] for fila in filas_de_la_tabla(respuesta)] == [
            "BH-2025",
            "ST-1027",
            "BH-4072",
        ]

    def test_la_ventana_en_la_modificacion(self, cliente, con_catalogo, avisos):
        """[CP-1756]"""
        antes = codigos(con_catalogo)

        respuesta = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            datos_de_la_modificacion(con_catalogo, archivo_excel=ejemplo()),
            con_catalogo.pk,
        )

        assert es_la_ventana_de_las_columnas(respuesta)
        assert desplegable(respuesta, "columna_codigo") == (OPCIONES, "")
        assert codigos(con_catalogo) == antes
        assert avisos == []
        assert mail.outbox == []

    @pytest.mark.parametrize(
        "archivo_catalogo, mensaje",
        [
            (xlsx([], encabezados=None), "El catálogo no tiene productos."),
            (
                xlsx([("TOR001", 950)], encabezados=("Artículo", "Valor")),
                "El catálogo debe tener al menos tres columnas: código, nombre y precio.",
            ),
        ],
        ids=["vacio", "dos_columnas"],
    )
    def test_archivos_que_no_abren_la_ventana_en_el_alta(
        self, cliente, media, anuncios, archivo_catalogo, mensaje
    ):
        """[CP-1757] pasos 1 y 2"""
        respuesta = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=archivo_catalogo))

        assert errores(respuesta) == {"archivo_excel": ["El catálogo tiene 1 problema:", mensaje]}
        assert not es_la_ventana_de_las_columnas(respuesta)
        assert temporales(media) == []
        assert anuncios == []

    def test_un_archivo_de_dos_columnas_en_la_modificacion(
        self, cliente, gerente, con_catalogo, anuncios
    ):
        """[CP-1757] paso 3"""
        antes = codigos(con_catalogo)
        dos_columnas = xlsx([("TOR001", 950)], encabezados=("Artículo", "Valor"))

        respuesta = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            datos_de_la_modificacion(con_catalogo, archivo_excel=dos_columnas),
            con_catalogo.pk,
        )

        mensajes = [
            "El catálogo tiene 1 problema:",
            "El catálogo debe tener al menos tres columnas: código, nombre y precio.",
        ]
        assert errores(respuesta) == {"archivo_excel": mensajes}
        assert codigos(con_catalogo) == antes
        assert [(a["operacion"], a["solo_gerente"]) for a in anuncios] == [
            ("Catálogo rechazado", True)
        ]
        assert [correo.to for correo in mail.outbox] == [["gerente@gama.com"]]


# ---------------------------------------------------------------------------- 37. los errores


class TestLosErroresDeLaVentana:
    @pytest.mark.parametrize(
        "elegidas, mensajes",
        [
            ({"codigo": ""}, ["seleccione la columna del código."]),
            (
                {"codigo": "", "nombre": "", "precio": ""},
                [
                    "seleccione la columna del código.",
                    "seleccione la columna del nombre.",
                    "seleccione la columna del precio.",
                ],
            ),
            ({"codigo": "2"}, ["cada dato debe estar en una columna distinta."]),
        ],
        ids=["sin_el_codigo", "sin_ninguna", "repetida"],
    )
    def test_columnas_sin_elegir_o_repetidas(self, cliente, elegidas, mensajes):
        """[CP-1758]"""
        ventana = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))

        respuesta = elegir(cliente, ventana, URL_COLUMNAS_ALTA, **elegidas)

        assert es_la_ventana_de_las_columnas(respuesta)
        # Los errores van arriba de la tabla (pedido del autor, 18/11/2026).
        contenido = pagina(respuesta)
        for mensaje in mensajes:
            assert mensaje in texto(respuesta)
            assert contenido.index(mensaje) < contenido.index("<table")
        assert len(filas_de_la_tabla(respuesta)) == 3
        if "nombre" not in elegidas:
            assert desplegable(respuesta, "columna_nombre")[1] == "2"
            assert desplegable(respuesta, "columna_precio")[1] == "5"
        assert not Proveedor.objects.exists()

    @pytest.mark.parametrize("codigo", ["9", "tres"])
    def test_un_numero_que_no_es_una_columna(self, cliente, codigo):
        """[CP-1759]"""
        ventana = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))

        respuesta = elegir(cliente, ventana, URL_COLUMNAS_ALTA, codigo=codigo)

        assert es_la_ventana_de_las_columnas(respuesta)
        assert "seleccione la columna del código." in texto(respuesta)
        assert not Proveedor.objects.exists()


# ---------------------------------------------------------------------------- 38. aceptar y cancelar


class TestAceptarYCancelarLaVentana:
    def test_aceptar_en_el_alta(self, cliente, gerente, media, anuncios):
        """[CP-1760]"""
        ventana = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))

        confirmacion = elegir(cliente, ventana, URL_COLUMNAS_ALTA)

        contenido = texto(confirmacion)
        assert "está seguro de que quiere dar de alta al proveedor" in contenido
        assert "catálogo lista_perez.xlsx: 3 productos (3 nuevos)." in contenido
        assert not Proveedor.objects.exists()

        respuesta = enviar(cliente, URL_APLICAR_ALTA, ocultos(confirmacion))

        assert recarga(respuesta)
        proveedor = Proveedor.objects.get()
        assert del_catalogo(proveedor) == [
            ("BH-2025", "Destornillador Phillips Mango ergonómico PH3", Decimal("3450.00")),
            ("BH-4072", "Llave combinada Acabado espejo 10mm", Decimal("4410.00")),
            ("ST-1027", "Destornillador Phillips Aislado 1000V PH1", Decimal("4110.00")),
        ]
        assert ArchivoExcel.objects.get().nombre_archivo == "lista_perez.xlsx"
        assert temporales(media) == []
        assert sorted(a["operacion"] for a in anuncios) == [
            "Actualización de catálogo",
            "Alta de proveedor",
        ]

    def test_aceptar_en_la_modificacion(self, cliente, con_catalogo, anuncios):
        """[CP-1761]"""
        ventana = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            datos_de_la_modificacion(con_catalogo, archivo_excel=ejemplo()),
            con_catalogo.pk,
        )

        confirmacion = elegir(cliente, ventana, URL_COLUMNAS_EDICION, con_catalogo.pk)

        assert "catálogo lista_perez.xlsx: 3 productos (3 nuevos)." in texto(confirmacion)
        respuesta = enviar(cliente, URL_APLICAR_EDICION, ocultos(confirmacion), con_catalogo.pk)

        assert recarga(respuesta)
        # Los que ya tenía se conservan (D-952).
        assert codigos(con_catalogo) == [
            "BH-2025",
            "BH-4072",
            "CEM001",
            "ST-1027",
            "TOR001",
            "TOR002",
        ]
        assert "Modificación de proveedor" in [a["operacion"] for a in anuncios]

    def test_problemas_en_las_filas_en_el_alta(self, cliente, media, anuncios):
        """[CP-1762] paso 1"""
        ventana = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo(CON_PRECIO_NEGATIVO))
        )

        respuesta = elegir(cliente, ventana, URL_COLUMNAS_ALTA)

        assert errores(respuesta) == {
            "archivo_excel": [
                "El catálogo tiene 1 problema:",
                "Fila 3: el precio no puede ser negativo.",
            ]
        }
        assert respuesta.context["form"]["nombre_proveedor"].value() == DATOS["nombre_proveedor"]
        assert not Proveedor.objects.exists()
        assert temporales(media) == []
        assert anuncios == []
        assert mail.outbox == []

    def test_problemas_en_las_filas_en_la_modificacion(
        self, cliente, gerente, con_catalogo, media, anuncios
    ):
        """[CP-1762] paso 2"""
        antes = codigos(con_catalogo)
        ventana = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            datos_de_la_modificacion(
                con_catalogo,
                nombre_proveedor="Pérez Mayorista",
                archivo_excel=ejemplo(CON_PRECIO_NEGATIVO),
            ),
            con_catalogo.pk,
        )

        respuesta = elegir(cliente, ventana, URL_COLUMNAS_EDICION, con_catalogo.pk)

        problemas = ["El catálogo tiene 1 problema:", "Fila 3: el precio no puede ser negativo."]
        assert errores(respuesta) == {"archivo_excel": problemas}
        con_catalogo.refresh_from_db()
        assert con_catalogo.nombre_proveedor == "Distribuidora Pérez S.R.L."
        assert codigos(con_catalogo) == antes
        assert temporales(media) == []
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Catálogo rechazado",
                "detalle": (
                    "Distribuidora Pérez S.R.L. (lista_perez.xlsx): El catálogo tiene 1 "
                    "problema: Fila 3: el precio no puede ser negativo."
                ),
                "exito": True,
                "error": None,
                "solo_gerente": True,
            }
        ]
        assert [correo.subject for correo in mail.outbox] == [
            "Catálogo rechazado: Distribuidora Pérez S.R.L."
        ]

    def test_cancelar_en_el_alta(self, cliente, media, anuncios):
        """[CP-1763] paso 1"""
        ventana = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))

        respuesta = enviar(cliente, URL_VOLVER_ALTA, ocultos(ventana))

        form = respuesta.context["form"]
        assert not form.errors
        assert form["nombre_proveedor"].value() == DATOS["nombre_proveedor"]
        assert temporales(media) == []
        assert not Proveedor.objects.exists()
        assert anuncios == []

    def test_cancelar_en_la_modificacion(self, cliente, con_catalogo, media, avisos):
        """[CP-1763] paso 2"""
        antes = codigos(con_catalogo)
        ventana = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            datos_de_la_modificacion(
                con_catalogo, nombre_proveedor="Pérez Mayorista", archivo_excel=ejemplo()
            ),
            con_catalogo.pk,
        )

        respuesta = enviar(cliente, URL_VOLVER_EDICION, ocultos(ventana), con_catalogo.pk)

        assert respuesta.context["form"]["nombre_proveedor"].value() == "Pérez Mayorista"
        con_catalogo.refresh_from_db()
        assert con_catalogo.nombre_proveedor == "Distribuidora Pérez S.R.L."
        assert codigos(con_catalogo) == antes
        assert temporales(media) == []
        assert avisos == []

    def test_una_referencia_alterada_en_la_ventana(self, cliente):
        """[CP-1764] paso 1"""
        ventana = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))
        referencia = ocultos(ventana)["catalogo_temporal"]

        respuesta = elegir(
            cliente, ventana, URL_COLUMNAS_ALTA, catalogo_temporal=referencia[:-1] + "x"
        )

        assert NO_DISPONIBLE in texto(respuesta)
        assert not Proveedor.objects.exists()

    def test_la_referencia_de_la_ventana_en_la_confirmacion(self, cliente):
        """[CP-1764] paso 2"""
        ventana = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))

        respuesta = enviar(cliente, URL_APLICAR_ALTA, ocultos(ventana))

        assert not recarga(respuesta)
        assert NO_DISPONIBLE in texto(respuesta)
        assert not Proveedor.objects.exists()


# ---------------------------------------------------------------------------- 39. las observaciones


class TestLasObservacionesEnLaConfirmacion:
    def test_con_observaciones_en_el_alta(self, cliente):
        """[CP-1765] paso 1"""
        ventana = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))

        confirmacion = elegir(cliente, ventana, URL_COLUMNAS_ALTA)

        contenido = texto(confirmacion)
        assert "observaciones:" in contenido
        for codigo, nombre, _ in [
            ("BH-2025", "Destornillador Phillips Mango ergonómico PH3", None),
            ("ST-1027", "Destornillador Phillips Aislado 1000V PH1", None),
            ("BH-4072", "Llave combinada Acabado espejo 10mm", None),
        ]:
            assert f'{codigo} "{nombre}": {SIN_CODIGO_DEL_SISTEMA}'.lower() in contenido

    def test_con_observaciones_en_la_modificacion(self, cliente, gerente, con_catalogo, avisos):
        """[CP-1765] pasos 2 y 3"""
        nuevo = xlsx(
            [
                ("TOR001", "Caja de tornillos 6x40", 950),
                ("TOR009", "Martillo carpintero 16 oz", 9800),
            ]
        )
        confirmacion = enviar(
            cliente,
            URL_CONFIRMAR_EDICION,
            datos_de_la_modificacion(con_catalogo, archivo_excel=nuevo),
            con_catalogo.pk,
        )

        contenido = texto(confirmacion)
        linea = f'tor009 "martillo carpintero 16 oz": {SIN_CODIGO_DEL_SISTEMA}'
        assert "observaciones:" in contenido
        assert linea in contenido
        assert contenido.count(SIN_CODIGO_DEL_SISTEMA) == 1

        enviar(cliente, URL_APLICAR_EDICION, ocultos(confirmacion), con_catalogo.pk)

        assert "Catálogo con observaciones" in [a["operacion"] for a in avisos]
        assert "Observaciones del catálogo de Distribuidora Pérez S.R.L." in [
            correo.subject for correo in mail.outbox
        ]

    def test_sin_observaciones(self, cliente):
        """[CP-1766]"""
        confirmacion = enviar(
            cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(TRES_PRODUCTOS))
        )

        contenido = texto(confirmacion)
        assert "catálogo lista_perez.xlsx: 3 productos (3 nuevos)." in contenido
        assert "observaciones:" not in contenido

    def test_muchas_observaciones(self, cliente):
        """[CP-1767]"""
        doce = [
            (f"P{numero:02d}", f"Llave combinada Acabado espejo {numero + 5}mm", 4000 + numero)
            for numero in range(1, 13)
        ]
        confirmacion = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=xlsx(doce)))

        contenido = texto(confirmacion)
        assert contenido.count(SIN_CODIGO_DEL_SISTEMA) == 12
        for codigo, nombre, _ in doce:
            assert f'{codigo} "{nombre}"'.lower() in contenido


# ---------------------------------------------------------------------------- 40. el recorrido


class TestElRecorridoConLasColumnas:
    def test_del_archivo_con_columnas_desconocidas_al_catalogo_cargado(
        self, cliente, gerente, media, avisos
    ):
        """[CP-1768]"""
        # Paso 1: el alta con el archivo de títulos que no se reconocen.
        assert pedir(cliente, URL_AGREGAR).status_code == 200
        ventana = enviar(cliente, URL_CONFIRMAR_ALTA, dict(DATOS, archivo_excel=ejemplo()))
        assert es_la_ventana_de_las_columnas(ventana)

        # Paso 2: elegir el código y aceptar la ventana.
        confirmacion = elegir(cliente, ventana, URL_COLUMNAS_ALTA)
        contenido = texto(confirmacion)
        assert "catálogo lista_perez.xlsx: 3 productos (3 nuevos)." in contenido
        assert "observaciones:" in contenido

        # Paso 3: aceptar la confirmación.
        assert recarga(enviar(cliente, URL_APLICAR_ALTA, ocultos(confirmacion)))
        proveedor = Proveedor.objects.get()
        assert sorted(a["operacion"] for a in avisos) == [
            "Actualización de catálogo",
            "Alta de proveedor",
            "Catálogo con observaciones",
        ]
        assert "Observaciones del catálogo de Distribuidora Pérez S.R.L." in [
            correo.subject for correo in mail.outbox
        ]

        # Paso 4: la ventana del catálogo.
        catalogo = texto(pedir(cliente, URL_VER_CATALOGO, proveedor.pk))
        for codigo, nombre in [
            ("BH-2025", "Destornillador Phillips Mango ergonómico PH3"),
            ("ST-1027", "Destornillador Phillips Aislado 1000V PH1"),
            ("BH-4072", "Llave combinada Acabado espejo 10mm"),
        ]:
            assert codigo.lower() in catalogo
            assert nombre.lower() in catalogo
