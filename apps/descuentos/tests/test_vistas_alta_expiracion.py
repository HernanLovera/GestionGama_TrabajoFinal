"""
Pruebas de la ventana del alta automática del descuento por expiración (CU-90) —
Gestión Gama.

Pruebas de integración y funcionales: cada una usa la ventana con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-90, CU-119, el contrato CO-102 y su DSD, RNF-05, RNF-10, RF-20, RF-21,
los puntos de contacto DEP-07a y DEP-07b y las decisiones del autor D-149,
D-153 a D-155, D-216, D-217, D-219 a D-226, D-250 a D-253 y D-743.

Los lotes del producto se cargan en el alta del producto, antes de esta ventana:
creado el descuento, ya no se pide su carga (D-743).

La ventana la abre la pantalla del alta de inventario, después de registrar un
producto expirable (D-216), con la dirección que le da descuentos. Del código
existente se toman solo el dato "form" que la ventana entrega a la plantilla y el
nombre de la URL de la pantalla del inventario. Las URL de la ventana y los
nombres de los campos (los del modelo) son los acordados (D-226).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "creado con éxito"      el descuento se registró (CU-90 paso 5)
  "no se creó"            el usuario canceló (CU-90 secuencia alternativa 3)
  "no se pudo crear"      falla inesperada al registrar
  "no tiene acceso"       falta el permiso de alta del descuento por expiración
  "no existe"             el producto no existe o está dado de baja
  "no es expirable"       el producto no es expirable
  "ya tiene un descuento" el producto ya tiene un descuento por expiración
El nombre del descuento o del producto aparece entre comillas en esos mensajes (en
el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso de alta (o sin el de cargar lotes)
    se quita ese permiso de la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core import mail
from django.db import DatabaseError
from django.urls import reverse
from freezegun import freeze_time

from apps.clientes.models import Cliente
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, Descuento
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL_VENTANA = "descuentos:alta_automatica_expiracion"  # la ventana del producto
URL_CONFIRMAR = "descuentos:aplicar_alta_automatica_expiracion"  # "Confirmar": registra
URL_CANCELAR = "descuentos:cancelar_alta_automatica_expiracion"  # "Cancelar" y la cruz
URL_INVENTARIO = "inventario:inventario"

CAMPOS = {"nombre_desc", "porcentaje_desc", "dias_anticipacion"}


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def ventana(cliente, producto):
    """Abre la ventana del alta del descuento del producto (pedido de HTMX)."""
    return cliente.get(reverse(URL_VENTANA, args=[producto.pk]), HTTP_HX_REQUEST="true")


def enviar(cliente, url, producto, datos=None):
    """Envía la ventana del producto (pedido de HTMX, sin recargar)."""
    return cliente.post(reverse(url, args=[producto.pk]), datos or {}, HTTP_HX_REQUEST="true")


def formulario(**cambios):
    """Los datos del descuento, como los envía el navegador."""
    datos = {"nombre_desc": "Vencimiento latex", "porcentaje_desc": "25", "dias_anticipacion": "10"}
    datos.update({campo: "" if valor is None else valor for campo, valor in cambios.items()})
    return datos


def errores(respuesta):
    """Errores del formulario, por campo."""
    return respuesta.context["form"].errors


def recarga(respuesta):
    """La respuesta recarga la pantalla del inventario (termina el pedido del descuento)."""
    return respuesta.headers.get("HX-Refresh") == "true"


def lleva_a(respuesta, producto):
    """La respuesta lleva a la ventana del alta del descuento de otro producto."""
    return respuesta.status_code == 302 and respuesta.url == reverse(
        URL_VENTANA, args=[producto.pk]
    )


def inventario(cliente):
    """La pantalla del inventario, donde aparecen los mensajes al recargarse."""
    return pagina(cliente.get(reverse(URL_INVENTARIO)))


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de alta del descuento por expiración (D-220)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-90)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_alta(usuario):
    """El empleado pierde el permiso de alta del descuento por expiración."""
    usuario.roles.set([rol_sin_permiso("descuentos.alta_descuento_expiracion")])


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
# 14. ALTA AUTOMÁTICA DEL DESCUENTO POR EXPIRACIÓN — CU-90, CO-102, D-219 a D-226
# ############################################################################


class TestAccesoAltaExpiracion:
    @pytest.mark.parametrize(
        "url, metodo", [(URL_VENTANA, "get"), (URL_CONFIRMAR, "post"), (URL_CANCELAR, "post")]
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, paquete_expirable, url, metodo):
        """[CP-423]"""
        respuesta = getattr(client, metodo)(reverse(url, args=[paquete_expirable.pk]))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_alta(
        self, cliente, paquete_expirable, sin_permiso_de_alta, anuncios
    ):
        """[CP-425]"""
        respuestas = [
            ventana(cliente, paquete_expirable),
            enviar(cliente, URL_CONFIRMAR, paquete_expirable, formulario()),
            enviar(cliente, URL_CANCELAR, paquete_expirable),
        ]

        for respuesta in respuestas:
            contenido = pagina(respuesta)
            assert "no tiene acceso" in contenido
            assert "latex interior 4 l" not in contenido
        assert not DescPorExpiracion.objects.exists()
        assert anuncios == []


class TestAltaExpiracion:
    def test_la_ventana_muestra_el_producto_y_el_formulario_vacio(self, cliente, paquete_expirable):
        """[CP-426]"""
        respuesta = ventana(cliente, paquete_expirable)

        contenido = pagina(respuesta)
        assert "latex interior 4 l" in contenido and "lat004" in contenido
        form = respuesta.context["form"]
        assert set(form.fields) == CAMPOS
        assert all(form[campo].value() in (None, "") for campo in CAMPOS)  # el nombre, vacío
        assert reverse(URL_CONFIRMAR, args=[paquete_expirable.pk]) in contenido
        # Cerrar la ventana es cancelar: no hay forma de cerrarla sin avisarlo.
        assert reverse(URL_CANCELAR, args=[paquete_expirable.pk]) in contenido
        assert "cerrarmodal()" not in contenido

    def test_confirmar_registra_el_descuento(self, cliente, usuario, paquete_expirable, anuncios):
        """[CP-427]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, paquete_expirable, formulario())

        descuento = DescPorExpiracion.objects.get(producto=paquete_expirable)
        assert descuento.nombre_desc == "Vencimiento latex"
        assert descuento.porcentaje_desc == 25
        assert descuento.dias_anticipacion == 10
        assert descuento.estado_desc == "Inactivo"  # sin lotes (D-155)
        assert not descuento.producto.lotes.exists()  # los lotes se cargan en el alta (D-743)
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de descuento por expiración",
                "detalle": "Vencimiento latex",
                "exito": True,
                "error": None,
            }
        ]
        # LAT004 tiene stock sin cargar, pero los lotes no se piden después del
        # descuento (D-743): no tiene fraccionado, se recarga.
        assert recarga(respuesta)
        contenido = inventario(cliente)
        mensaje = "descuento por expiración &quot;vencimiento latex&quot; creado con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"nombre_desc": None}, "nombre_desc"),
            ({"porcentaje_desc": None}, "porcentaje_desc"),
            ({"dias_anticipacion": None}, "dias_anticipacion"),
            ({"nombre_desc": "V" * 51}, "nombre_desc"),
            ({"porcentaje_desc": "0"}, "porcentaje_desc"),
            ({"porcentaje_desc": "100"}, "porcentaje_desc"),
            ({"porcentaje_desc": "12.5"}, "porcentaje_desc"),
            ({"porcentaje_desc": "abc"}, "porcentaje_desc"),
            ({"dias_anticipacion": "1"}, "dias_anticipacion"),
            ({"dias_anticipacion": "2.5"}, "dias_anticipacion"),
            ({"dias_anticipacion": "abc"}, "dias_anticipacion"),
        ],
    )
    def test_un_dato_invalido_se_informa_en_su_campo(
        self, cliente, paquete_expirable, anuncios, cambios, campo
    ):
        """[CP-428]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, paquete_expirable, formulario(**cambios))

        assert set(errores(respuesta)) == {campo}
        assert not recarga(respuesta)  # la ventana sigue abierta, con el error
        assert not DescPorExpiracion.objects.exists()
        assert anuncios == []

    @pytest.mark.parametrize(
        "cambios",
        [
            {"porcentaje_desc": "1"},
            {"porcentaje_desc": "99"},
            {"dias_anticipacion": "2"},
            {"nombre_desc": "V" * 50},
        ],
    )
    def test_valores_limite_validos(self, cliente, paquete_expirable, cambios):
        """[CP-429]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, paquete_expirable, formulario(**cambios))

        assert DescPorExpiracion.objects.filter(producto=paquete_expirable).exists()
        assert recarga(respuesta)

    def test_cancelar_no_crea_el_descuento(self, cliente, paquete_expirable, anuncios):
        """[CP-430]"""
        respuesta = enviar(cliente, URL_CANCELAR, paquete_expirable, formulario())

        assert recarga(respuesta)
        assert not DescPorExpiracion.objects.exists()
        assert anuncios == []
        assert (
            "no se creó el descuento por expiración de &quot;latex interior 4 l&quot;"
            in inventario(cliente)
        )

    @pytest.mark.parametrize("decision", ["confirmar", "cancelar"])
    def test_despues_del_paquete_se_pide_el_del_fraccionado(
        self, cliente, paquete_expirable_por_peso, decision
    ):
        """[CP-431]"""
        paquete = paquete_expirable_por_peso
        fraccionado = paquete.producto_fraccionado
        url = URL_CONFIRMAR if decision == "confirmar" else URL_CANCELAR

        respuesta_paquete = enviar(cliente, url, paquete, formulario(nombre_desc="Vto cemento"))
        respuesta_fraccionado = enviar(
            cliente, url, fraccionado, formulario(nombre_desc="Vto cemento suelto")
        )

        assert lleva_a(respuesta_paquete, fraccionado)
        # El fraccionado no tiene stock (no se cargan lotes) ni a quién seguir.
        assert recarga(respuesta_fraccionado)
        creados = set(DescPorExpiracion.objects.values_list("producto__cod_producto", flat=True))
        contenido = inventario(cliente)
        if decision == "confirmar":
            assert creados == {"CEM001", "CEM001F"}
            assert "&quot;vto cemento&quot; creado con éxito" in contenido
            assert "&quot;vto cemento suelto&quot; creado con éxito" in contenido
            assert "cargados con éxito" not in contenido  # sin carga de lotes (D-743)
        else:
            assert creados == set()
            assert "de &quot;bolsa de cemento 25 kg&quot;" in contenido
            assert "de &quot;bolsa de cemento 25 kg - a granel&quot;" in contenido

    def test_fraccionado_que_ya_tiene_descuento(self, cliente, paquete_expirable_por_peso):
        """[CP-432]"""
        fraccionado = paquete_expirable_por_peso.producto_fraccionado
        DescPorExpiracion.crear("Vto cemento suelto", 40, 5, fraccionado)

        respuesta = enviar(
            cliente,
            URL_CONFIRMAR,
            paquete_expirable_por_peso,
            formulario(nombre_desc="Vto cemento"),
        )

        assert DescPorExpiracion.objects.filter(producto=paquete_expirable_por_peso).exists()
        # No hay ventana del fraccionado (ya tiene descuento) ni carga de lotes (D-743).
        assert recarga(respuesta)

    @pytest.mark.parametrize(
        "caso, aviso",
        [
            ("inexistente", "no existe"),
            ("dado_de_baja", "no existe"),
            ("no_expirable", "no es expirable"),
            ("con_descuento", "ya tiene un descuento"),
        ],
    )
    def test_producto_que_no_admite_el_alta(
        self, cliente, paquete_expirable, otro_paquete, anuncios, caso, aviso
    ):
        """[CP-433]"""
        producto = paquete_expirable
        if caso == "inexistente":
            producto = ProductoEmpaquetado(pk=999999)
        elif caso == "dado_de_baja":
            ProductoEmpaquetado.objects.filter(pk=producto.pk).update(baja=True)
        elif caso == "no_expirable":
            producto = otro_paquete
        else:
            DescPorExpiracion.crear("Vencimiento anterior", 10, 5, producto)

        respuestas = [
            ventana(cliente, producto),
            enviar(cliente, URL_CONFIRMAR, producto, formulario()),
            enviar(cliente, URL_CANCELAR, producto),
        ]

        for respuesta in respuestas:
            assert aviso in pagina(respuesta)
        nombres = set(DescPorExpiracion.objects.values_list("nombre_desc", flat=True))
        assert "Vencimiento latex" not in nombres
        assert anuncios == []

    @pytest.mark.parametrize("fraccionable", [False, True], ids=["empaquetado", "fraccionable"])
    def test_falla_inesperada_al_registrar(
        self,
        cliente,
        usuario,
        paquete_expirable,
        paquete_expirable_por_peso,
        anuncios,
        fraccionable,
    ):
        """[CP-434]"""
        producto = paquete_expirable_por_peso if fraccionable else paquete_expirable

        with patch.object(DescPorExpiracion, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_CONFIRMAR, producto, formulario())

        assert not DescPorExpiracion.objects.exists()
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de descuento por expiración",
                "detalle": "Vencimiento latex",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        # El pedido sigue igual que al cancelar: con el fraccionado, si lo hay.
        if fraccionable:
            assert lleva_a(respuesta, producto.producto_fraccionado)
        else:
            assert recarga(respuesta)
        assert (
            f"no se pudo crear el descuento por expiración de &quot;{producto.nombre.lower()}&quot;"
            in inventario(cliente)
        )

    @pytest.mark.parametrize("con_permiso", [True, False], ids=["con_permiso", "sin_permiso"])
    def test_creado_el_descuento_no_se_piden_los_lotes(
        self, cliente, usuario, paquete_expirable, paquete_expirable_por_peso, con_permiso
    ):
        """[CP-435]"""
        if not con_permiso:
            # Antes CP-481: sin el permiso de cargar lotes, lo mismo.
            usuario.roles.set([rol_sin_permiso("inventario.cargar_lotes")])

        latex = enviar(cliente, URL_CONFIRMAR, paquete_expirable, formulario())
        cemento = enviar(
            cliente,
            URL_CONFIRMAR,
            paquete_expirable_por_peso,
            formulario(nombre_desc="Vto cemento"),
        )

        # Los dos tienen su descuento y siguen sin lotes: se cargan en el alta del
        # producto, antes del descuento (D-743).
        for producto in (paquete_expirable, paquete_expirable_por_peso):
            assert DescPorExpiracion.objects.filter(producto=producto, baja=False).exists()
            assert not producto.lotes.exists()
        assert recarga(latex)
        assert lleva_a(cemento, paquete_expirable_por_peso.producto_fraccionado)


# ############################################################################
# 25. CAJA BLANCA DEL ALTA AUTOMÁTICA POR EXPIRACIÓN — D-914
# ############################################################################


class TestCajaBlancaAltaAutomatica:
    def test_al_registrar_otro_le_creo_un_descuento(self, cliente, paquete_expirable, anuncios):
        """[CP-1645]"""
        crear = DescPorExpiracion.crear

        def con_un_alta_en_el_medio(*args, **kwargs):
            # Entre la validación del formulario y el registro, otro usuario le crea uno.
            crear("Creado mientras tanto", 10, 5, kwargs["producto"])
            return crear(*args, **kwargs)

        with patch.object(DescPorExpiracion, "crear", side_effect=con_un_alta_en_el_medio):
            respuesta = enviar(cliente, URL_CONFIRMAR, paquete_expirable, formulario())

        assert not recarga(respuesta)
        assert respuesta.context["form"].non_field_errors()
        nombres = list(DescPorExpiracion.objects.values_list("nombre_desc", flat=True))
        assert nombres == ["Creado mientras tanto"]
        assert anuncios == []


# ############################################################################
# 26. RECORRIDO COMPLETO DE LOS CASOS DE USO — CU-90, D-949
# ############################################################################


class TestRecorridoCompletoDelAltaExpiracion:
    @freeze_time("2026-11-10 13:00:00")
    def test_recorrido_completo_del_alta_de_un_descuento_por_expiracion(
        self, cliente, usuario, datos_paquete, anuncios, django_capture_on_commit_callbacks
    ):
        """[CP-1707]"""
        from apps.inventario.tests.test_vistas_alta_producto import formulario as alta

        Cliente.crear("Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100")
        datos = alta(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_paquete=1,
            cant_stock=30,
        )

        # 1. El alta del producto expirable con stock lleva a la carga de sus lotes.
        respuesta = cliente.post(
            reverse("inventario:aplicar_agregar"), datos, HTTP_HX_REQUEST="true"
        )
        latex = ProductoEmpaquetado.objects.get(cod_producto="LAT004")
        carga = reverse("inventario:cargar_lotes", args=[latex.pk])
        assert respuesta.status_code == 302 and respuesta.url == carga

        # 2. Cargar los dos lotes y confirmar: sigue la ventana del descuento.
        cliente.get(carga, HTTP_HX_REQUEST="true")
        for cantidad, fecha in (("10", "2026-11-15"), ("20", "2026-12-30")):
            cliente.post(
                reverse("inventario:agregar_lote", args=[latex.pk]),
                {"cantidad": cantidad, "fecha": fecha},
                HTTP_HX_REQUEST="true",
            )
        confirmada = cliente.post(
            reverse("inventario:aplicar_lotes", args=[latex.pk]), HTTP_HX_REQUEST="true"
        )
        assert sorted(latex.lotes.values_list("fecha_expiracion", "cant_unidades")) == [
            (date(2026, 11, 15), Decimal("10")),
            (date(2026, 12, 30), Decimal("20")),
        ]
        assert confirmada.status_code == 302 and confirmada.url == reverse(
            URL_VENTANA, args=[latex.pk]
        )
        assert set(ventana(cliente, latex).context["form"].fields) == CAMPOS

        # 3. Confirmar el descuento: queda registrado con los lotes, activo y notificado.
        with django_capture_on_commit_callbacks(execute=True):
            creado = enviar(
                cliente,
                URL_CONFIRMAR,
                latex,
                {
                    "nombre_desc": "Vencimiento latex",
                    "porcentaje_desc": "25",
                    "dias_anticipacion": "10",
                },
            )
        assert recarga(creado)
        descuento = DescPorExpiracion.objects.get(producto=latex)
        assert (
            descuento.nombre_desc,
            descuento.porcentaje_desc,
            descuento.dias_anticipacion,
            descuento.estado_desc,
        ) == ("Vencimiento latex", 25, 10, Descuento.EstadoDescuento.ACTIVO)
        assert descuento.producto.lotes.count() == 2
        assert [
            (a["usuario"], a["exito"])
            for a in anuncios
            if a["operacion"] == "Alta de descuento por expiración"
        ] == [(usuario, True)]
        assert [correo.to for correo in mail.outbox] == [["carlos.benitez@correo.com"]]
        contenido = inventario(cliente)
        assert "registrado con éxito" in contenido
        assert "cargados con éxito" in contenido
        assert "&quot;vencimiento latex&quot; creado con éxito" in contenido
