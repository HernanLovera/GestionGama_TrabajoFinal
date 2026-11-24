"""
Pruebas de la pantalla de modificación de la fórmula de cálculo (CU-24) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base (la fórmula y los precios de venta) y lo que
se anuncia para las notificaciones.

Fuentes: CU-23, CU-24, los contratos CO-25, CO-26 y CO-27, el DSS de CU-24, los DSD
de CO-25, CO-26 y CO-27, RF-06, RF-20, RNF-10 y las decisiones del autor D-45,
D-65 y D-120 a D-128.

Del código existente se toman solo los nombres de las URL (modificar_formula,
confirmar_formula, aplicar_formula), los nombres de los campos (iva, ganancia,
password) y el dato "form" que la pantalla entrega a la plantilla (D-89). La URL de
"Cancelar" (volver_formula) es la acordada (D-120).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "se modificarán los precios de todos los productos"  el aviso de la confirmación
                                                       (CU-24 paso 5)
  "éxito"            la fórmula se modificó (CU-24 paso 8)
  "no tiene acceso"  falta el permiso de modificar la fórmula (D-121)
  "no se pudo"       falla inesperada (D-124)

La contraseña se verifica con el usuario de la sesión (DSD de CO-27, D-45): el
gerente de prueba tiene una contraseña real, sin simuladores.

Puntos de contacto simulados (D-43: solo en las fronteras):
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado de la fórmula
    lanza DatabaseError.
Los permisos no se simulan: el empleado real no tiene el permiso de modificar la
fórmula (D-121).
"""

import time
from decimal import ROUND_HALF_UP, Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    HistorialProducto,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    ProductoFraccionado,
    Tamano,
)
from apps.notificaciones.models import Notificacion
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

URL_FORMULARIO = "inventario:modificar_formula"
URL_GUARDAR = "inventario:confirmar_formula"  # "Guardar": pide la contraseña
URL_CANCELAR = "inventario:volver_formula"  # "Cancelar" en la confirmación
URL_CONFIRMAR = "inventario:aplicar_formula"  # "Confirmar": verifica y aplica
URL_INVENTARIO = "inventario:inventario"
URLS_POST = [URL_GUARDAR, URL_CANCELAR, URL_CONFIRMAR]

CONTRASENA = "Clave-del-gerente-1"
AVISO = "se modificarán los precios de todos los productos"
DETALLE = (
    "IVA 10 %, ganancia 40 %. "
    "Se actualizaron los precios de todos los productos según la nueva fórmula."
)
DETALLE_FALLA = "Se intentó aplicar IVA 10 %, ganancia 40 %. La fórmula y los precios no cambiaron."


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def enviar(cliente, nombre, iva="10", ganancia="40", password=None):
    """Envía el pedido desde la pantalla (HTMX, sin recargar) con los parámetros."""
    datos = {"iva": iva, "ganancia": ganancia}
    if password is not None:
        datos["password"] = password
    return cliente.post(reverse(nombre), datos, HTTP_HX_REQUEST="true")


def errores(respuesta):
    """Errores del formulario que muestra la respuesta, por campo."""
    return respuesta.context["form"].errors


def vigente():
    """Parámetros de la fórmula guardada."""
    formula = FormulaCalculo.obtener_formula()
    return formula.iva, formula.ganancia


def precio(producto):
    producto.refresh_from_db()
    return producto.precio_venta


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def gerente(db):
    """Gerente activo, con contraseña: tiene el permiso de modificar la fórmula."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com", password=CONTRASENA
    )


@pytest.fixture
def cliente(client, gerente):
    """Cliente con una sesión iniciada por el gerente (precondición de CU-24)."""
    client.force_login(gerente)
    return client


@pytest.fixture
def cliente_empleado(db, client):
    """Cliente con una sesión iniciada por un empleado: no puede modificar la fórmula."""
    empleado = crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")
    client.force_login(empleado)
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
# 15. MODIFICACIÓN DE LA FÓRMULA DE CÁLCULO (PANTALLA) — CU-23, CU-24, CO-25 a
#     CO-27, D-45, D-65, D-120 a D-128
# ############################################################################


class TestAccesoFormula:
    @pytest.mark.parametrize(
        "nombre_url, metodo",
        [(URL_FORMULARIO, "get")] + [(nombre, "post") for nombre in URLS_POST],
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, formula, nombre_url, metodo):
        """[CP-233]"""
        respuesta = getattr(client, metodo)(reverse(nombre_url))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    @pytest.mark.parametrize("rol", ["gerente", "empleado"])
    def test_boton_de_la_formula_segun_el_permiso(self, request, formula, rol):
        """[CP-235]"""
        cliente = request.getfixturevalue("cliente" if rol == "gerente" else "cliente_empleado")

        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))

        assert (reverse(URL_FORMULARIO) in contenido) is (rol == "gerente")
        assert "(100% + 21% + 103%) / 100 = 2,24" in contenido  # la fórmula vigente, para todos

    def test_sin_el_permiso_de_modificar_la_formula(
        self, cliente_empleado, formula, paquete, anuncios
    ):
        """[CP-236]"""
        respuestas = [cliente_empleado.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true")]
        respuestas += [
            enviar(cliente_empleado, nombre, password=CONTRASENA) for nombre in URLS_POST
        ]

        for respuesta in respuestas:
            assert "no tiene acceso" in pagina(respuesta)
        assert vigente() == (21, 103)
        assert precio(paquete) == Decimal("2240.00")
        assert anuncios == []


class TestModificarFormula:
    def test_formulario_con_los_parametros_vigentes(self, cliente, formula):
        """[CP-237]"""
        respuesta = cliente.get(reverse(URL_FORMULARIO), HTTP_HX_REQUEST="true")

        form = respuesta.context["form"]
        assert set(form.fields) == {"iva", "ganancia"}
        assert (str(form["iva"].value()), str(form["ganancia"].value())) == ("21", "103")
        assert "(100% + 21% + 103%) / 100 = 2,24" in pagina(respuesta)

    def test_guardar_muestra_la_nueva_expresion_y_pide_la_contrasena(
        self, cliente, formula, paquete, anuncios
    ):
        """[CP-238]"""
        contenido = pagina(enviar(cliente, URL_GUARDAR))

        assert "(100% + 10% + 40%) / 100 = 1,50" in contenido
        assert AVISO in contenido
        assert 'name="password"' in contenido
        assert vigente() == (21, 103)
        assert precio(paquete) == Decimal("2240.00")
        assert anuncios == []

    def test_cancelar_vuelve_al_formulario_con_los_parametros(self, cliente, formula):
        """[CP-239]"""
        respuesta = enviar(cliente, URL_CANCELAR)

        form = respuesta.context["form"]
        assert (str(form["iva"].value()), str(form["ganancia"].value())) == ("10", "40")
        assert AVISO not in pagina(respuesta)
        assert vigente() == (21, 103)

    def test_confirmar_con_la_contrasena_correcta(
        self, cliente, gerente, formula, paquete, fraccionado, anuncios
    ):
        """[CP-240]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, password=CONTRASENA)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert vigente() == (10, 40)
        # CU-23: los precios se recalculan con el factor 1,50.
        assert precio(paquete) == Decimal("1500.00")  # 1000 × 1,50
        assert precio(fraccionado) == Decimal("15.00")  # 1500 / 100
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Modificación de fórmula de cálculo",
                "detalle": DETALLE,
                "exito": True,
                "error": None,
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        mensaje = "fórmula de cálculo modificada con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')
        assert "(100% + 10% + 40%) / 100 = 1,50" in contenido

    @pytest.mark.parametrize("password", ["", "otra-clave"])
    def test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir(
        self, cliente, formula, paquete, anuncios, password
    ):
        """[CP-241]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, password=password)

        assert "HX-Refresh" not in respuesta.headers
        assert "password" in errores(respuesta)
        contenido = pagina(respuesta)
        assert AVISO in contenido  # sigue en la confirmación
        assert "(100% + 10% + 40%) / 100 = 1,50" in contenido  # con los parámetros cargados
        assert vigente() == (21, 103)
        assert precio(paquete) == Decimal("2240.00")
        assert anuncios == []

    def test_sin_limite_de_intentos(self, cliente, formula, anuncios):
        """[CP-242]"""
        for _ in range(5):
            enviar(cliente, URL_CONFIRMAR, password="otra-clave")

        respuesta = enviar(cliente, URL_CONFIRMAR, password=CONTRASENA)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert vigente() == (10, 40)
        assert len(anuncios) == 1

    @pytest.mark.parametrize(
        "iva, ganancia, campo",
        [
            ("", "40", "iva"),
            ("10", "", "ganancia"),
            ("10.5", "40", "iva"),
            ("10", "4.5", "ganancia"),
            ("diez", "40", "iva"),
            ("0", "40", "iva"),
            ("100", "40", "iva"),
            ("10", "0", "ganancia"),
            ("10", "-5", "ganancia"),
        ],
    )
    def test_un_parametro_invalido_se_informa_en_su_campo(
        self, cliente, formula, anuncios, iva, ganancia, campo
    ):
        """[CP-243]"""
        respuesta = enviar(cliente, URL_GUARDAR, iva, ganancia)

        assert campo in errores(respuesta)
        assert AVISO not in pagina(respuesta)
        assert vigente() == (21, 103)
        assert anuncios == []

    @pytest.mark.parametrize("iva, ganancia", [("1", "1"), ("99", "1")])
    def test_valores_limite_validos(self, cliente, formula, iva, ganancia):
        """[CP-244]"""
        assert AVISO in pagina(enviar(cliente, URL_GUARDAR, iva, ganancia))

        enviar(cliente, URL_CONFIRMAR, iva, ganancia, password=CONTRASENA)

        assert vigente() == (int(iva), int(ganancia))

    def test_al_confirmar_un_parametro_invalido(self, cliente, formula, anuncios):
        """[CP-245]"""
        respuesta = enviar(cliente, URL_CONFIRMAR, "100", "40", password=CONTRASENA)

        assert "HX-Refresh" not in respuesta.headers
        assert "iva" in errores(respuesta)
        assert AVISO not in pagina(respuesta)
        assert vigente() == (21, 103)
        assert anuncios == []

    def test_un_precio_de_venta_superior_al_maximo(self, cliente, formula, datos_paquete, anuncios):
        """[CP-246]"""
        # Con ganancia 9880 el factor es 100,01: 99.999.999,99 × 100,01 supera el máximo.
        producto = ProductoEmpaquetado.crear(
            **dict(datos_paquete, precio_compra=Decimal("99999999.99"))
        )

        respuesta = enviar(cliente, URL_CONFIRMAR, "21", "9880", password=CONTRASENA)

        assert "HX-Refresh" not in respuesta.headers
        form = respuesta.context["form"]
        assert set(form.fields) == {"iva", "ganancia"}  # vuelve al formulario
        assert (str(form["iva"].value()), str(form["ganancia"].value())) == ("21", "9880")
        assert "tor001" in pagina(respuesta)  # el error nombra el producto
        assert vigente() == (21, 103)
        assert precio(producto) == Decimal("223999999.98")
        assert anuncios == []

    def test_falla_inesperada_al_modificar_la_formula(
        self, cliente, gerente, formula, paquete, anuncios
    ):
        """[CP-247]"""
        with patch.object(FormulaCalculo, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_CONFIRMAR, password=CONTRASENA)

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert vigente() == (21, 103)
        assert precio(paquete) == Decimal("2240.00")
        assert anuncios == [
            {
                "usuario": gerente,
                "operacion": "Modificación de fórmula de cálculo",
                "detalle": DETALLE_FALLA,
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        contenido = pagina(cliente.get(reverse(URL_INVENTARIO)))
        assert "no se pudo" in contenido
        assert contenido.index("no se pudo") < contenido.index('id="tabla-productos"')


# ############################################################################
# 23. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-418, D-421
# ############################################################################


class TestDatosControladosFormula:
    def test_cancelar_con_los_parametros_validados(self, cliente, anuncios):
        """[CP-821] paso 1"""
        respuesta = enviar(cliente, URL_CANCELAR, iva="010", ganancia="040", password="cualquiera")

        form = respuesta.context["form"]
        assert not form.errors
        assert (str(form["iva"].value()), str(form["ganancia"].value())) == ("10", "40")
        contenido = pagina(respuesta)
        assert AVISO not in contenido
        assert 'name="password"' not in contenido
        assert vigente() == (21, 103)
        assert anuncios == []

    @pytest.mark.parametrize(
        "parametros, campo", [({"iva": "abc"}, "iva"), ({"ganancia": "0"}, "ganancia")]
    )
    def test_cancelar_con_un_parametro_alterado(self, cliente, anuncios, parametros, campo):
        """[CP-821] paso 2"""
        respuesta = enviar(cliente, URL_CANCELAR, **parametros)

        assert set(errores(respuesta)) == {campo}
        assert AVISO not in pagina(respuesta)
        assert vigente() == (21, 103)
        assert anuncios == []


# ############################################################################
# LOS NÚMEROS FUERA DE RANGO — D-699
# ############################################################################


@pytest.mark.django_db
class TestGananciaFueraDeRango:
    def test_la_ganancia_fuera_de_rango(self, cliente, formula, anuncios):
        """[CP-1307]"""
        for valor in ("2147483648", "9" * 31):
            respuesta = enviar(cliente, URL_GUARDAR, iva="21", ganancia=valor)
            assert errores(respuesta)["ganancia"] == [
                "La ganancia no puede superar 2.147.483.647."
            ], valor
        formula.refresh_from_db()
        assert (formula.iva, formula.ganancia) == (21, 103)
        assert anuncios == []


# ############################################################################
# 30. RENDIMIENTO DE LA MODIFICACIÓN DE LA FÓRMULA — RNF-12, D-1296
# ############################################################################


def redondeado(monto):
    """Al centavo, con la mitad hacia arriba."""
    return monto.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@pytest.fixture
def mil_productos(db):
    """
    Los datos del caso: 1000 paquetes activos con precio de compra (los 200
    primeros con su fraccionado), 20 dados de baja y 20 con precio de compra 0,
    dados de alta como en el sistema, con la fórmula vigente (IVA 21 %, ganancia
    103 %). Se cargan antes de empezar a medir.
    """
    clasificaciones = {
        "categoria": Categoria.objects.create(nombre="Fijaciones"),
        "marca": Marca.objects.create(nombre="Bahco"),
        "modelo": Modelo.objects.create(nombre="Estándar"),
        "tamano": Tamano.objects.create(nombre="6x40 mm"),
    }

    def alta(codigo, nombre, compra, **extra):
        return ProductoEmpaquetado.crear(
            **{
                "nombre": nombre,
                "cod_producto": codigo,
                "tipo_medicion": "Unidades",
                "precio_compra": compra,
                "es_fraccionable": False,
                "es_expirable": False,
                "cant_paquete": Decimal("100"),
                "cant_reposicion": 20,
                "cant_stock": Decimal("40"),
                "umbral_minimo": 10,
                **clasificaciones,
                **extra,
            }
        )

    for numero in range(1, 1001):
        codigo = f"REN{numero:04d}"
        fraccion = {"es_fraccionable": True, "cod_fraccionable": f"{codigo}F"}
        alta(
            codigo,
            f"Caja de tornillos 6x40 n.º {numero}",
            Decimal("100.00") + numero,
            **(fraccion if numero <= 200 else {}),
        )
    for numero in range(1, 21):
        alta(f"BAJ{numero:03d}", f"Caja de clavos n.º {numero}", Decimal("500.00")).dar_baja()
        alta(f"CER{numero:03d}", f"Pincel n.º {numero}", Decimal("0.00"))


class TestRendimientoDeLaFormula:
    def test_el_recalculo_de_1000_productos_en_menos_de_2_minutos(
        self, cliente, mil_productos, django_capture_on_commit_callbacks
    ):
        """[CP-2263]"""
        # Los 40 omitidos, por su número: una lista fija, para que la base no
        # tenga que resolver una subconsulta en cada control.
        numeros = list(
            ProductoEmpaquetado.objects.exclude(cod_producto__startswith="REN").values_list(
                "pk", flat=True
            )
        )
        assert len(numeros) == 40
        omitidos = ProductoEmpaquetado.objects.filter(pk__in=numeros)
        antes_omitidos = {p.cod_producto: (p.precio_compra, p.precio_venta) for p in omitidos}
        entradas_antes = HistorialProducto.objects.count()
        entradas_omitidos = HistorialProducto.objects.filter(producto_id__in=numeros).count()

        # Pasos 1 y 2: confirmar la fórmula nueva y medir hasta la respuesta,
        # con el log y la notificación del final.
        inicio = time.perf_counter()
        with django_capture_on_commit_callbacks(execute=True):
            respuesta = enviar(
                cliente, URL_CONFIRMAR, iva="21", ganancia="110", password=CONTRASENA
            )
        duracion = time.perf_counter() - inicio

        assert respuesta.status_code == 200
        assert duracion < 120, f"el recálculo tardó {duracion:.1f} segundos"

        # Cada paquete: su precio de compra × 2,31; cada fraccionado: el de su
        # paquete dividido por el contenido (100).
        paquetes = ProductoEmpaquetado.objects.filter(cod_producto__startswith="REN")
        assert paquetes.count() == 1000
        esperados = {}
        for paquete in paquetes:
            venta = redondeado(paquete.precio_compra * Decimal("2.31"))
            assert paquete.precio_venta == venta, paquete.cod_producto
            esperados[paquete.pk] = venta
        assert esperados[ProductoEmpaquetado.objects.get(cod_producto="REN0001").pk] == Decimal(
            "233.31"
        )
        assert esperados[ProductoEmpaquetado.objects.get(cod_producto="REN1000").pk] == Decimal(
            "2541.00"
        )
        fraccionados = ProductoFraccionado.objects.all()
        assert fraccionados.count() == 200
        for fraccionado in fraccionados:
            venta = redondeado(esperados[fraccionado.producto_origen_id] / 100)
            assert fraccionado.precio_venta == venta, fraccionado.cod_producto
            esperados[fraccionado.pk] = venta
        assert ProductoFraccionado.objects.get(cod_producto="REN0001F").precio_venta == Decimal(
            "2.33"
        )

        # Cada uno de los 1200 tiene una entrada nueva con su precio nuevo; los
        # 40 omitidos no cambian ni suman entradas.
        assert HistorialProducto.objects.count() == entradas_antes + 1200
        for producto_id, venta in esperados.items():
            ultima = HistorialProducto.objects.filter(producto_id=producto_id).latest("pk")
            assert ultima.precio_venta == venta, producto_id
        assert {
            p.cod_producto: (p.precio_compra, p.precio_venta) for p in omitidos
        } == antes_omitidos
        assert HistorialProducto.objects.filter(producto_id__in=numeros).count() == (
            entradas_omitidos
        )

        # El log, la notificación y el mensaje de éxito.
        [log] = LogAuditoria.objects.filter(operacion="Modificación de fórmula de cálculo")
        assert log.instancia_posterior["productos recalculados"] == 1200
        [notificacion] = Notificacion.objects.filter(operacion="Modificación de fórmula de cálculo")
        assert notificacion.mensaje.startswith(
            "Modificación de fórmula de cálculo: IVA 21 %, ganancia 110 %."
        )
        assert "modificada con éxito" in pagina(cliente.get(reverse(URL_INVENTARIO)))
