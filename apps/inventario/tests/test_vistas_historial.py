"""
Pruebas de la ventana del historial de un producto (CU-120) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página) y lo que se anuncia para las notificaciones.

Fuentes: CU-120, CU-121, el modelo relacional (HistorialProducto) y las
decisiones del autor D-282 y D-289 a D-292.

Del código existente se toma solo el nombre de la URL de la pantalla del
inventario. La URL de la ventana y los datos que entrega a la plantilla
(producto y entradas) son los acordados (D-292).

Los mensajes se reconocen por una frase clave (D-83):
  "no existe"   el producto no existe

Los usuarios tienen roles reales (D-578): el empleado, el rol Empleado; el
usuario sin el permiso de ver el inventario, un rol Cajero que no lo tiene
(D-577, CP-1134). Las notificaciones se reciben con un oyente de prueba anotado
en la señal operacion_realizada (D-43: solo en las fronteras).
"""

import re
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .test_models import datos_modificacion

URL_HISTORIAL = "inventario:historial_producto"  # el botón del reloj de la fila
URL_INVENTARIO = "inventario:inventario"


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas y con los espacios normalizados."""
    assert respuesta.status_code == 200
    return re.sub(r"\s+", " ", respuesta.content.decode().lower())


def ver_historial(cliente, producto_pk, **parametros):
    return cliente.get(
        reverse(URL_HISTORIAL, args=[producto_pk]), parametros, HTTP_HX_REQUEST="true"
    )


@pytest.fixture
def usuario(db):
    """Empleado activo."""
    return crear_usuario(roles=[Rol.objects.get(pk=2)])


@pytest.fixture
def cliente(client, usuario):
    client.force_login(usuario)
    return client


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
# 21. HISTORIAL DE UN PRODUCTO (PANTALLA) — CU-120, D-289 a D-292
# ############################################################################


class TestHistorialDeProducto:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, paquete):
        """[CP-551]"""
        respuesta = client.get(reverse(URL_HISTORIAL, args=[paquete.pk]))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_boton_a_la_derecha_del_nombre_en_cada_fila(self, cliente, paquete_fraccionable):
        """[CP-552]"""
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        fraccionado = paquete_fraccionable.producto_fraccionado
        for producto in (paquete_fraccionable, fraccionado):
            boton = reverse(URL_HISTORIAL, args=[producto.pk])
            assert boton in contenido, producto.cod_producto
            # En la celda del nombre: después del nombre y antes del código.
            nombre = contenido.index(producto.nombre.lower())
            codigo = contenido.index(
                f'<td class="col-codigo">{producto.cod_producto.lower()}</td>', nombre
            )
            assert nombre < contenido.index(boton, nombre) < codigo

    def test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja(
        self, cliente, paquete, anuncios
    ):
        """[CP-553]"""
        paquete.modificar(**datos_modificacion(paquete, nombre="Tornillos 6x40"))
        paquete.modificar(**datos_modificacion(paquete, precio_compra=Decimal("2000")))

        respuesta = ver_historial(cliente, paquete.pk)

        nombres = [entrada.nombre for entrada in respuesta.context["entradas"]]
        assert nombres == ["Tornillos 6x40", "Tornillos 6x40", "Caja de tornillos 6x40"]
        contenido = pagina(respuesta)
        assert "historial de cambios de tornillos 6x40" in contenido  # con su nombre actual
        # Las columnas: los datos que guarda el historial, sin los identificadores.
        for columna in (
            "fecha y hora",
            "tipo",
            "código",
            "nombre",
            "categoría",
            "marca",
            "tamaño",
            "modelo",
            "p. compra",
            "p. venta",
            "umbral",
            "reposición",
        ):
            assert f">{columna}</th>" in contenido, columna
        # La fila del alta, con sus valores.
        alta = respuesta.context["entradas"][2]
        fecha = timezone.localtime(alta.fecha_hora).strftime("%d/%m/%Y %H:%M")
        for valor in (
            fecha,
            "empaquetado",
            "tor001",
            "fijaciones",
            "bahco",
            "6x40 mm",
            "b640",
            "1.000,00",
            "2.240,00",
        ):
            assert valor in contenido, valor
        assert ">cerrar</button>" not in contenido  # se cierra solo con la X de la esquina
        assert anuncios == []  # es una consulta: no se anuncia

    def test_un_fraccionado_no_tiene_compra_umbral_ni_reposicion(self, cliente, fraccionado):
        """[CP-554]"""
        respuesta = ver_historial(cliente, fraccionado.pk)

        (entrada,) = respuesta.context["entradas"]
        assert entrada.tipo_producto == "Fraccionado"
        fila = re.search(r"<tbody>.*?</tbody>", pagina(respuesta)).group(0)
        assert fila.count("&mdash;") == 3  # precio de compra, umbral y reposición vacíos
        assert "22,40" in fila

    def test_es_de_solo_lectura_y_no_controla_mas_que_la_sesion(self, cliente, paquete):
        """[CP-555] (modificado por D-577)"""
        ProductoEmpaquetado.objects.filter(pk=paquete.pk).update(baja=True)
        respuesta = ver_historial(cliente, paquete.pk)

        assert len(respuesta.context["entradas"]) == 1
        assert "tor001" in pagina(respuesta)

    def test_el_historial_pide_el_permiso_de_ver_el_inventario(self, client, paquete):
        """[CP-1134]"""
        client.force_login(crear_usuario(roles=[Rol.objects.get(pk=2)]))
        assert "tor001" in pagina(ver_historial(client, paquete.pk))

        cajero = Rol.objects.create(nombre_rol="Cajero", descripcion="Cobra ventas.")
        cajero.permisos.set(Permiso.objects.filter(nombre="ventas.ver_ventas"))
        client.force_login(crear_usuario(roles=[cajero]))
        respuesta = ver_historial(client, paquete.pk)

        contenido = pagina(respuesta)
        assert "no tiene acceso al inventario." in contenido
        assert "tor001" not in contenido

    def test_producto_inexistente(self, cliente, db):
        """[CP-556]"""
        assert "no existe" in pagina(ver_historial(cliente, 999999))

    def test_las_entradas_se_muestran_de_a_diez(self, cliente, paquete):
        """[CP-557]"""
        for numero in range(1, 12):  # 11 cambios: con el alta, 12 entradas
            paquete.modificar(**datos_modificacion(paquete, cant_reposicion=20 + numero))

        primera = ver_historial(cliente, paquete.pk)
        segunda = ver_historial(cliente, paquete.pk, page="2")

        assert [e.cant_reposicion for e in primera.context["entradas"]] == list(range(31, 21, -1))
        assert [e.cant_reposicion for e in segunda.context["entradas"]] == [
            21,
            20,
        ]  # la última, el alta
        contenido = pagina(primera)
        assert "página 1 de 2" in contenido
        siguiente = reverse(URL_HISTORIAL, args=[paquete.pk]) + "?page=2"
        assert siguiente in contenido  # el botón de la página siguiente
        # Una página que no existe muestra la última.
        assert len(ver_historial(cliente, paquete.pk, page="9").context["entradas"]) == 2
