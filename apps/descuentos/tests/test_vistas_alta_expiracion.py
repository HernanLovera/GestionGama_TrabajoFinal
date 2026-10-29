"""
Pruebas de la ventana del alta automática del descuento por expiración (CU-90) —
Gestión Gama.

Pruebas de integración y funcionales: cada una usa la ventana con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-90, CU-119, el contrato CO-102 y su DSD, RNF-05, RNF-10, RF-20, RF-21,
los puntos de contacto DEP-07a y DEP-07b y las decisiones del autor D-149,
D-153 a D-155, D-216, D-217, D-219 a D-226 y D-250 a D-253.

Creado el descuento de un producto con stock, se abre la carga automática de sus
lotes (D-252). Para seguir el pedido hasta el final, las pruebas cargan los lotes
en esa ventana, como lo haría el usuario.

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
  "cargados con éxito"    se cargaron los lotes del producto (CU-91 paso 6)
El nombre del descuento o del producto aparece entre comillas en esos mensajes (en
el HTML, &quot;).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: para un usuario sin el permiso de alta (o sin el de cargar lotes)
    se quita ese permiso de la respuesta provisoria de permisos;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from datetime import timedelta
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import PERMISOS_PROVISORIOS

URL_VENTANA = "descuentos:alta_automatica_expiracion"  # la ventana del producto
URL_CONFIRMAR = "descuentos:aplicar_alta_automatica_expiracion"  # "Confirmar": registra
URL_CANCELAR = "descuentos:cancelar_alta_automatica_expiracion"  # "Cancelar" y la cruz
URL_INVENTARIO = "inventario:inventario"
URL_CARGAR_LOTES = "descuentos:cargar_lotes"  # la carga automática de los lotes
URL_AGREGAR_LOTE = "descuentos:agregar_lote"  # "+" de esa ventana
URL_CONFIRMAR_LOTES = "descuentos:aplicar_lotes"  # "Confirmar" de esa ventana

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


def lleva_a_los_lotes(respuesta, producto):
    """La respuesta lleva a la carga automática de los lotes del descuento del producto."""
    descuento = DescPorExpiracion.objects.get(producto=producto, baja=False)
    return respuesta.status_code == 302 and respuesta.url == reverse(
        URL_CARGAR_LOTES, args=[descuento.pk]
    )


def cargar_lotes(cliente, producto):
    """
    En la carga automática del producto, carga todas sus unidades en un lote que
    vence en 30 días y confirma, como lo haría el usuario. Devuelve la respuesta
    de "Confirmar".
    """
    descuento = DescPorExpiracion.objects.get(producto=producto, baja=False)
    cliente.get(reverse(URL_CARGAR_LOTES, args=[descuento.pk]), HTTP_HX_REQUEST="true")
    vence = (timezone.localdate() + timedelta(days=30)).isoformat()
    cliente.post(
        reverse(URL_AGREGAR_LOTE, args=[descuento.pk]),
        {"cantidad": str(producto.cant_stock.normalize()), "fecha": vence},
        HTTP_HX_REQUEST="true",
    )
    return cliente.post(reverse(URL_CONFIRMAR_LOTES, args=[descuento.pk]), HTTP_HX_REQUEST="true")


def inventario(cliente):
    """La pantalla del inventario, donde aparecen los mensajes al recargarse."""
    return pagina(cliente.get(reverse(URL_INVENTARIO)))


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de alta del descuento por expiración (D-220)."""
    return Usuario.objects.create(email="empleado@gama.com", rol="empleado", is_active=True)


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-90)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_alta():
    """El empleado pierde el permiso de alta del descuento por expiración."""
    with patch.dict(PERMISOS_PROVISORIOS, {"descuentos.alta_descuento_expiracion": set()}):
        yield


@pytest.fixture
def sin_permiso_de_lotes():
    """El empleado pierde el permiso de cargar lotes."""
    with patch.dict(PERMISOS_PROVISORIOS, {"descuentos.cargar_lotes": set()}):
        yield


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
        assert not descuento.lotes.exists()  # los lotes son otro paso (D-224)
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de descuento por expiración",
                "detalle": "Vencimiento latex",
                "exito": True,
                "error": None,
            }
        ]
        # LAT004 tiene stock: sigue la carga de sus lotes (D-252).
        assert lleva_a_los_lotes(respuesta, paquete_expirable)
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
        assert lleva_a_los_lotes(respuesta, paquete_expirable)  # tiene stock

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
        if decision == "confirmar":
            # CEM001 tiene 12 bolsas: primero se cargan sus lotes (D-224, D-252).
            assert lleva_a_los_lotes(respuesta_paquete, paquete)
            respuesta_paquete = cargar_lotes(cliente, paquete)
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
            assert "cargados con éxito" in contenido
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
        assert lleva_a_los_lotes(respuesta, paquete_expirable_por_peso)
        # Cargados sus lotes, no hay ventana del fraccionado: ya tiene descuento.
        assert recarga(cargar_lotes(cliente, paquete_expirable_por_peso))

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

    def test_con_stock_se_abre_la_carga_de_lotes(self, cliente, paquete_expirable):
        """[CP-435]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, paquete_expirable, formulario())

        # LAT004 tiene 30 unidades en stock: creado su descuento, la respuesta lleva a
        # la carga automática de sus lotes, con las 30 unidades por cargar.
        assert lleva_a_los_lotes(respuesta, paquete_expirable)
        descuento = DescPorExpiracion.objects.get(producto=paquete_expirable)
        ventana_lotes = cliente.get(respuesta.url, HTTP_HX_REQUEST="true")
        assert "cargue las 30 unidades restantes para continuar" in pagina(ventana_lotes)

        # Cargados los lotes, no tiene fraccionado: recarga el inventario.
        assert recarga(cargar_lotes(cliente, paquete_expirable))
        assert descuento.lotes.count() == 1
        contenido = inventario(cliente)
        assert "&quot;vencimiento latex&quot; creado con éxito" in contenido
        assert "cargados con éxito" in contenido

    @pytest.mark.parametrize("fraccionable", [False, True], ids=["empaquetado", "fraccionable"])
    def test_sin_el_permiso_de_cargar_lotes_sigue_como_antes(
        self,
        cliente,
        paquete_expirable,
        paquete_expirable_por_peso,
        sin_permiso_de_lotes,
        fraccionable,
    ):
        """[CP-481]"""
        producto = paquete_expirable_por_peso if fraccionable else paquete_expirable

        respuesta = enviar(cliente, URL_CONFIRMAR, producto, formulario())

        # Sin el permiso no se abre la carga: las unidades quedan por cargar (D-253).
        assert DescPorExpiracion.objects.filter(producto=producto).exists()
        if fraccionable:
            assert lleva_a(respuesta, producto.producto_fraccionado)
        else:
            assert recarga(respuesta)
