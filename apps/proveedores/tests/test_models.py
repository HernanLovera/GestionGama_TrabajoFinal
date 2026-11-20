"""
Pruebas del modelo del módulo de Proveedores — Gestión Gama.

Pruebas unitarias del modelo (paso 1 del plan, D-766): las reglas de cada dato,
el correo único, el alta, la modificación, los pendientes del proveedor y la
baja lógica, el estado del proveedor y las operaciones simultáneas.

Fuentes: CU-28, CU-29, CU-30, CO-32 a CO-36, los DSD de CO-32 a CO-36, RF-09,
el modelo relacional y las decisiones del autor D-766 a D-779.

Los pedidos pendientes son del módulo de pedidos: se simula su punto de
contacto (D-775). Las consultas de disponibilidad se guardan directamente en la
base (D-779); las pruebas de la baja con consultas pendientes fallan hasta que
exista su modelo (paso 7, D-774).

Sección 18 (paso 8): abrir el enlace de la respuesta del proveedor y
registrarla (CU-33, CO-128 a CO-130, D-954 y D-955). Las consultas se guardan
directamente en la base, con sus respuestas enviadas y los códigos de sus
enlaces conocidos por la prueba.

Sección 21 (paso 9): el cierre de la consulta, el análisis de las respuestas,
finalizarla, el correo y la tarea programada (CU-34, RF-07, D-975 a D-980).
"""

import threading
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from freezegun import freeze_time

from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.proveedores.models import Consulta, ItemConsulta, Proveedor, RespuestaProveedor
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import (
    DATOS_VALIDOS,
    datos_consulta,
    datos_respuesta,
    en_hora,
    guardar_consulta,
    guardar_proveedor,
    huella,
)

# Los atributos de Proveedor, por dato del alta.
ATRIBUTO = {
    "nombre": "nombre_proveedor",
    "correo": "correo_proveedor",
    "direccion": "direccion_proveedor",
    "telefono": "telefono_proveedor",
}
OBLIGATORIO = {
    "nombre": "El nombre es obligatorio.",
    "correo": "El correo es obligatorio.",
}
FORMATO_TELEFONO = "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones."
FORMATO_CORREO = "El correo debe tener el formato nombre@dominio.extensión."
DADO_DE_BAJA = "El proveedor ya está dado de baja."
PENDIENTES = "El proveedor tiene pedidos o consultas de disponibilidad pendientes: {}."
REPETIDO_PEREZ = 'Ya existe un proveedor con ese correo: "Distribuidora Pérez S.R.L.".'
REPETIDO_GOMEZ = 'Ya existe un proveedor con ese correo: "Ferretera Gómez" (dado de baja).'

# Un correo con el formato correcto de 80 caracteres (los rótulos del dominio,
# de menos de 64): con una "b" más tiene 81.
CORREO_DE_80 = "ventas@" + "a" * 60 + "." + "b" * 8 + ".com"


# ---------------------------------------------------------------------------- ayudas


def crear(**cambios):
    """Da de alta un proveedor con los datos válidos, cambiando los indicados."""
    return Proveedor.crear(**dict(DATOS_VALIDOS, **cambios))


def errores_del_alta(**cambios):
    """Los errores, por atributo, del alta con esos cambios (que debe rechazarse)."""
    with pytest.raises(ValidationError) as rechazo:
        crear(**cambios)
    return rechazo.value.message_dict


def datos_de(proveedor):
    proveedor.refresh_from_db()
    return (
        proveedor.nombre_proveedor,
        proveedor.correo_proveedor,
        proveedor.direccion_proveedor,
        proveedor.telefono_proveedor,
        proveedor.baja,
    )


def modificar(proveedor, **cambios):
    """Modifica el proveedor con sus datos actuales, cambiando los indicados."""
    datos = {
        "nombre": proveedor.nombre_proveedor,
        "direccion": proveedor.direccion_proveedor,
        "telefono": proveedor.telefono_proveedor,
    }
    datos.update(cambios)
    return proveedor.modificar(**datos)


def en_otra_conexion(funcion):
    """
    Ejecuta la función en otro hilo, con su propia conexión a la base. Devuelve
    el hilo y un diccionario donde queda lo que devolvió ("resultado") o el
    error ("error").
    """
    salida = {}

    def correr():
        try:
            salida["resultado"] = funcion()
        except Exception as error:  # noqa: BLE001
            salida["error"] = error
        finally:
            connection.close()

    hilo = threading.Thread(target=correr)
    hilo.start()
    return hilo, salida


# ############################################################################
# 1. ALTA DE PROVEEDOR — CU-28, CO-32, D-767 a D-772, D-776
# ############################################################################


@pytest.mark.django_db
class TestAltaDeProveedor:
    def test_alta_con_datos_validos(self):
        """[CP-1386]"""
        proveedor = crear()

        assert Proveedor.objects.count() == 1
        assert datos_de(proveedor) == (
            "Distribuidora Pérez S.R.L.",
            "ventas@perez.com.ar",
            "Av. San Martín 1234, Salta",
            "3874123456",
            False,
        )
        assert proveedor == Proveedor.objects.get()

    @pytest.mark.parametrize("vacio", ["", "   "], ids=["vacios", "solo-espacios"])
    def test_alta_sin_telefono_ni_direccion(self, vacio):
        """[CP-1387]"""
        proveedor = crear(direccion=vacio, telefono=vacio)

        assert datos_de(proveedor) == (
            "Distribuidora Pérez S.R.L.",
            "ventas@perez.com.ar",
            "",
            "",
            False,
        )

    def test_se_quitan_los_espacios_de_los_extremos(self):
        """[CP-1388]"""
        proveedor = crear(
            nombre="  Distribuidora Pérez S.R.L.  ",
            correo=" ventas@perez.com.ar ",
            direccion="  Av. San Martín 1234, Salta  ",
            telefono=" 3874123456 ",
        )

        assert datos_de(proveedor)[:4] == (
            "Distribuidora Pérez S.R.L.",
            "ventas@perez.com.ar",
            "Av. San Martín 1234, Salta",
            "3874123456",
        )

    @pytest.mark.parametrize("dato", ["nombre", "correo"])
    @pytest.mark.parametrize("valor", ["", "   "], ids=["vacio", "solo-espacios"])
    def test_dato_obligatorio(self, dato, valor):
        """[CP-1389]"""
        assert errores_del_alta(**{dato: valor}) == {ATRIBUTO[dato]: [OBLIGATORIO[dato]]}
        assert not Proveedor.objects.exists()

    def test_nombres_admitidos(self):
        """[CP-1390] paso 1"""
        nombres = [
            ("Ferretería 9 de Julio", "a@uno.com"),
            ("Pinturas & Afines (Sucursal 2)", "b@dos.com"),
            ("O'Higgins Hnos. - Mayorista", "c@tres.com"),
            ("ÑANDÚ S.A.", "d@cuatro.com"),
        ]

        for nombre, correo in nombres:
            proveedor = crear(nombre=nombre, correo=correo)
            assert datos_de(proveedor)[0] == nombre
        assert Proveedor.objects.count() == 4

    def test_largo_maximo_del_nombre(self):
        """[CP-1390] pasos 2 y 3"""
        proveedor = crear(nombre="  " + "a" * 50 + "  ")
        errores = errores_del_alta(nombre="a" * 51, correo="otro@perez.com.ar")

        assert datos_de(proveedor)[0] == "a" * 50
        assert errores == {"nombre_proveedor": ["El nombre no puede superar los 50 caracteres."]}
        assert Proveedor.objects.count() == 1

    def test_telefono_valido(self):
        """[CP-1391] paso 1"""
        for telefono, correo in [("3874123456", "a@uno.com"), ("543874123456789", "b@dos.com")]:
            assert datos_de(crear(telefono=telefono, correo=correo))[3] == telefono
        assert Proveedor.objects.count() == 2

    @pytest.mark.parametrize(
        "telefono",
        [
            "387412345",
            "5438741234567890",
            "387-4123456",
            "387 4123456",
            "+543874123456",
            "٣٨٧٤١٢٣٤٥٦",
            "387412345678901234567",  # más largo que el tope de la base
        ],
    )
    def test_telefono_invalido(self, telefono):
        """[CP-1391] paso 2"""
        assert errores_del_alta(telefono=telefono) == {"telefono_proveedor": [FORMATO_TELEFONO]}
        assert not Proveedor.objects.exists()

    def test_correos_validos(self):
        """[CP-1392]"""
        correos = [
            "ventas@perez.com.ar",
            "compras+catalogo@mayorista.com",
            "VENTAS@GOMEZ.COM",
            '"ventas.norte"@lopez.com',
        ]

        for correo in correos:
            proveedor = crear(correo=correo)
            assert datos_de(proveedor)[1] == correo
        assert Proveedor.objects.count() == 4

    @pytest.mark.parametrize(
        "correo",
        [
            "ventasperez.com.ar",
            "ventas@",
            "@perez.com.ar",
            "ventas@perez",
            "ventas@localhost",
            "ventas@[192.168.0.1]",
            "ventas perez@perez.com.ar",
            "ventas@pe\nrez.com.ar",
        ],
    )
    def test_correo_invalido(self, correo):
        """[CP-1393] paso 1"""
        assert errores_del_alta(correo=correo) == {"correo_proveedor": [FORMATO_CORREO]}
        assert not Proveedor.objects.exists()

    def test_largo_maximo_del_correo(self):
        """[CP-1393] paso 2"""
        assert len(CORREO_DE_80) == 80

        proveedor = crear(correo=CORREO_DE_80)
        errores = errores_del_alta(correo="x" + CORREO_DE_80)

        assert datos_de(proveedor)[1] == CORREO_DE_80
        assert errores == {"correo_proveedor": ["El correo no puede superar los 80 caracteres."]}
        assert Proveedor.objects.count() == 1

    def test_largo_maximo_de_la_direccion(self):
        """[CP-1394]"""
        proveedor = crear(direccion="  " + "d" * 80 + "  ")
        errores = errores_del_alta(direccion="d" * 81, correo="otro@perez.com.ar")

        assert datos_de(proveedor)[2] == "d" * 80
        assert errores == {
            "direccion_proveedor": ["La dirección no puede superar los 80 caracteres."]
        }
        assert Proveedor.objects.count() == 1

    def test_varios_errores_a_la_vez(self):
        """[CP-1395]"""
        errores = errores_del_alta(nombre="", correo="ventas@", telefono="387-412")

        assert errores == {
            "nombre_proveedor": [OBLIGATORIO["nombre"]],
            "correo_proveedor": [FORMATO_CORREO],
            "telefono_proveedor": [FORMATO_TELEFONO],
        }
        assert not Proveedor.objects.exists()

    @pytest.mark.parametrize(
        "correo, mensaje",
        [
            ("ventas@perez.com.ar", REPETIDO_PEREZ),
            ("VENTAS@Perez.com.AR", REPETIDO_PEREZ),
            (" ventas@perez.com.ar ", REPETIDO_PEREZ),
            ("pedidos@gomez.com", REPETIDO_GOMEZ),
            ("Pedidos@Gomez.com", REPETIDO_GOMEZ),
        ],
    )
    def test_correo_repetido(self, perez, gomez, correo, mensaje):
        """[CP-1396]"""
        assert errores_del_alta(nombre="Otro proveedor", correo=correo) == {
            "correo_proveedor": [mensaje]
        }
        assert Proveedor.objects.count() == 2

    def test_nombre_telefono_y_direccion_repetidos(self, perez):
        """[CP-1397]"""
        proveedor = crear(correo="otro@perez.com.ar")

        assert datos_de(proveedor)[0] == datos_de(perez)[0]
        assert datos_de(proveedor)[2:4] == datos_de(perez)[2:4]
        assert Proveedor.objects.count() == 2


@pytest.mark.django_db(transaction=True)
class TestAltasSimultaneas:
    def test_dos_altas_con_el_mismo_correo(self):
        """[CP-1398]"""
        with transaction.atomic():
            crear()
            hilo, segunda = en_otra_conexion(
                lambda: crear(nombre="Otro proveedor", correo="Ventas@Perez.com.ar")
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].message_dict == {"correo_proveedor": [REPETIDO_PEREZ]}
        assert list(Proveedor.objects.values_list("nombre_proveedor", flat=True)) == [
            "Distribuidora Pérez S.R.L."
        ]


# ############################################################################
# 2. MODIFICACIÓN DE PROVEEDOR — CU-29, CO-33, CO-34, D-767 a D-773, D-776
# ############################################################################


@pytest.mark.django_db
class TestModificacionDeProveedor:
    def test_modificar_con_datos_validos(self, perez):
        """[CP-1399]"""
        devuelto = perez.modificar(
            nombre="Pérez Mayorista",
            direccion="Belgrano 50, Jujuy",
            telefono="3885999888",
        )

        assert datos_de(perez) == (
            "Pérez Mayorista",
            "ventas@perez.com.ar",
            "Belgrano 50, Jujuy",
            "3885999888",
            False,
        )
        assert devuelto == perez

    def test_quitar_telefono_y_direccion(self, perez):
        """[CP-1400]"""
        perez.modificar(nombre="  Pérez Mayorista  ", direccion="  ", telefono="")

        assert datos_de(perez) == ("Pérez Mayorista", "ventas@perez.com.ar", "", "", False)

    @pytest.mark.parametrize(
        "dato, valor, mensaje",
        [
            ("nombre", "", OBLIGATORIO["nombre"]),
            ("nombre", "a" * 51, "El nombre no puede superar los 50 caracteres."),
            ("telefono", "387-412", FORMATO_TELEFONO),
            ("telefono", "387412345678901234567", FORMATO_TELEFONO),
            ("direccion", "d" * 81, "La dirección no puede superar los 80 caracteres."),
        ],
    )
    def test_modificar_con_datos_invalidos(self, perez, dato, valor, mensaje):
        """[CP-1401]"""
        antes = datos_de(perez)

        with pytest.raises(ValidationError) as rechazo:
            modificar(perez, **{dato: valor})

        assert rechazo.value.message_dict == {ATRIBUTO[dato]: [mensaje]}
        # El proveedor con el que se pidió la modificación, sin volver a leerlo.
        en_memoria = (
            perez.nombre_proveedor,
            perez.correo_proveedor,
            perez.direccion_proveedor,
            perez.telefono_proveedor,
            perez.baja,
        )
        assert en_memoria == antes
        assert datos_de(perez) == antes

    def test_no_se_modifica_un_proveedor_dado_de_baja(self, gomez):
        """[CP-1402]"""
        antes = datos_de(gomez)

        with pytest.raises(ValidationError) as rechazo:
            modificar(gomez, nombre="Gómez Hnos.")

        assert rechazo.value.messages == [DADO_DE_BAJA]
        assert datos_de(gomez) == antes


# ############################################################################
# 3. PENDIENTES Y BAJA DE PROVEEDOR — CU-30, CO-35, CO-36, D-772 a D-776
# ############################################################################


@pytest.mark.django_db
class TestBajaDeProveedor:
    def test_consultas_pendientes_del_proveedor(self, perez, lopez):
        """[CP-1403]"""
        guardar_consulta(4, "Pendiente", [perez, lopez])
        guardar_consulta(2, "Finalizada", [perez])
        guardar_consulta(3, "Pendiente", [perez, lopez], respondieron=[perez])
        guardar_consulta(5, "Pendiente", [lopez])
        diaz = guardar_proveedor("Díaz Bulonera", "info@diaz.com")

        def codigos(proveedor):
            return [consulta.cod_consulta for consulta in proveedor.consultas_pendientes()]

        assert codigos(perez) == ["CON-00000003", "CON-00000004"]
        assert codigos(lopez) == ["CON-00000003", "CON-00000004", "CON-00000005"]
        assert codigos(diaz) == []

    def test_dar_de_baja_un_proveedor(self, perez, lopez):
        """[CP-1404]"""
        guardar_consulta(2, "Finalizada", [perez])
        guardar_consulta(5, "Pendiente", [lopez])
        antes = datos_de(perez)

        perez.dar_baja()

        assert datos_de(perez) == antes[:4] + (True,)
        # Conserva su historial de consultas (CU-30 paso 5).
        consultas = RespuestaProveedor.objects.filter(proveedor=perez)
        assert list(consultas.values_list("consulta__cod_consulta", flat=True)) == ["CON-00000002"]

    def test_la_baja_se_rechaza_con_pedidos_pendientes(
        self, perez, martillo_y_clavos, gerente_de_la_consulta
    ):
        """[CP-1405]"""
        martillo, _ = martillo_y_clavos
        pedido_real(perez, martillo, 7, usuario=gerente_de_la_consulta)

        with pytest.raises(ValidationError) as rechazo:
            perez.dar_baja()

        assert rechazo.value.messages == [PENDIENTES.format("PED-00000007")]
        assert datos_de(perez)[4] is False

    @freeze_time("2026-11-15 10:00")
    def test_la_baja_se_rechaza_con_consultas_pendientes(self, perez, lopez):
        """[CP-1406]"""
        # La 4 está pendiente sin respuestas; en la 3, Pérez ya respondió pero
        # López no. Las dos vencieron el 12/11/2026 a las 9 y siguen pendientes.
        guardar_consulta(4, "Pendiente", [perez, lopez])
        guardar_consulta(3, "Pendiente", [perez, lopez], respondieron=[perez])
        guardar_consulta(2, "Finalizada", [perez])

        with pytest.raises(ValidationError) as rechazo:
            perez.dar_baja()

        assert rechazo.value.messages == [PENDIENTES.format("CON-00000003, CON-00000004")]
        assert datos_de(perez)[4] is False

    def test_la_baja_se_rechaza_con_pedidos_y_consultas_pendientes(
        self, perez, martillo_y_clavos, gerente_de_la_consulta
    ):
        """[CP-1407]"""
        martillo, _ = martillo_y_clavos
        guardar_consulta(4, "Pendiente", [perez])
        for numero in (9, 7):
            pedido_real(perez, martillo, numero, usuario=gerente_de_la_consulta)

        with pytest.raises(ValidationError) as rechazo:
            perez.dar_baja()

        assert rechazo.value.messages == [
            PENDIENTES.format("PED-00000007, PED-00000009, CON-00000004")
        ]
        assert datos_de(perez)[4] is False


# ############################################################################
# 4. INTEGRIDAD EN LA BASE — modelo relacional, D-769, D-771
# ############################################################################


@pytest.mark.django_db
class TestIntegridad:
    @pytest.mark.parametrize("correo", ["ventas@perez.com.ar", "VENTAS@PEREZ.COM.AR"])
    def test_el_correo_es_unico_en_la_base(self, perez, correo):
        """[CP-1410] paso 1"""
        with pytest.raises(IntegrityError), transaction.atomic():
            guardar_proveedor("Otro proveedor", correo)

    def test_nombre_y_telefono_no_son_unicos_en_la_base(self, perez):
        """[CP-1410] paso 2"""
        guardar_proveedor("Distribuidora Pérez S.R.L.", "otro@perez.com.ar", telefono="3874123456")

        assert Proveedor.objects.filter(telefono_proveedor="3874123456").count() == 2


# ############################################################################
# 18. LA RESPUESTA DEL PROVEEDOR — CU-33, CO-128 a CO-130, D-954, D-955
# ############################################################################

# Los códigos de los enlaces que recibieron Pérez y López en el correo de la
# consulta: la base guarda solo su huella (D-784).
CODIGO_PEREZ = "enlace-de-perez-a-la-consulta-uno-0123456789abcdefghij"
CODIGO_LOPEZ = "enlace-de-lopez-a-la-consulta-uno-0123456789abcdefghij"
CODIGO_INEXISTENTE = "un-codigo-que-nadie-recibio-0123456789abcdefghijklmnop"

# La fecha y hora de referencia, y las del vencimiento de la consulta, creada
# el 18/11/2026 a las 10:30 (vence a las 48 horas).
REFERENCIA = en_hora(19, 9)
VENCE = en_hora(20, 10, 30)
VENCIDO_A = en_hora(20, 10, 31)

NO_VALIDO = "El enlace no es válido."
USADO = "El enlace ya fue utilizado para responder la consulta."
VENCIDO = "El enlace venció: pasaron más de 48 horas desde la consulta."
SIN_DISPONIBILIDAD = "Indicá si tenés disponible el producto."
SIN_PRECIO = "El precio unitario es obligatorio."
PRECIO_NO_POSITIVO = "El precio debe ser mayor a 0."
PRECIO_DECIMALES = "El precio admite hasta dos decimales."
PRECIO_MAXIMO = "El precio no puede superar 99.999.999,99."
TOTAL_MAXIMO = "El precio total no puede superar 99.999.999,99."
SUMA_MAXIMA = "El total de la respuesta no puede superar 99.999.999,99."

# Lo que responde el proveedor: por código de producto, la disponibilidad y el
# precio unitario (D-955).
LOS_DOS = {"MAR001": (True, Decimal("1500.00")), "CLV001": (True, Decimal("900.50"))}
SOLO_MARTILLO = {"MAR001": (True, Decimal("1500.00")), "CLV001": (False, None)}
NINGUNO = {"MAR001": (False, None), "CLV001": (False, None)}


def guardar_consulta_con_enlaces(numero, enlaces, productos):
    """
    Guarda directamente en la base la consulta manual pendiente CON-<numero>
    del gerente, creada el 18/11/2026 a las 10:30, con esos productos y
    cantidades (en ese orden). Cada proveedor de "enlaces" tiene su respuesta
    pendiente y enviada, con la huella del código de su enlace.
    """
    consulta = Consulta.objects.create(
        **datos_consulta(
            crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario=f"g{numero}@gama.com"),
            numero=numero,
            fecha_hora_creacion=en_hora(18, 10, 30),
            fecha_hora_expiracion=VENCE,
        )
    )
    for proveedor, codigo in enlaces.items():
        respuesta = RespuestaProveedor.objects.create(
            **datos_respuesta(proveedor, consulta, codigo_enlace=huella(codigo))
        )
        for producto, cantidad in productos:
            ItemConsulta.objects.create(
                respuesta=respuesta, producto=producto, cant_solicitada=cantidad
            )
    return consulta


def respuesta_de(codigo):
    return RespuestaProveedor.objects.get(codigo_enlace=huella(codigo))


def como_quedo(codigo):
    """La respuesta del enlace y sus productos, como están en la base."""
    respuesta = respuesta_de(codigo)
    return (
        respuesta.estado,
        respuesta.fecha_hora_respuesta,
        respuesta.precio_total_consulta,
        [
            (
                item.producto.cod_producto,
                item.cant_solicitada,
                item.hay_disponible,
                item.precio_unit,
                item.precio_total,
            )
            for item in respuesta.items.order_by("pk")
        ],
    )


def sin_responder(cantidades):
    """Cómo queda una respuesta pendiente con esos productos y cantidades."""
    return ("Pendiente", None, None, [(c, n, None, None, None) for c, n in cantidades])


PENDIENTE_UNO = sin_responder([("MAR001", 20), ("CLV001", 5)])


def errores_de(rechazo):
    """Los errores de un rechazo, por código de producto ("__all__" los generales)."""
    if hasattr(rechazo, "error_dict"):
        return rechazo.message_dict
    return {"__all__": rechazo.messages}


@pytest.fixture
def martillo_y_clavos(db):
    """Los empaquetados MAR001 "Martillo carpintero" y CLV001 "Caja de clavos 2 pulgadas"."""
    FormulaCalculo.obtener_formula()
    clasificaciones = {
        "marca": Marca.objects.create(nombre="Stanley"),
        "modelo": Modelo.objects.create(nombre="STHT"),
        "categoria": Categoria.objects.create(nombre="Herramientas"),
        "tamano": Tamano.objects.create(nombre="Mediano"),
    }
    return [
        ProductoEmpaquetado.crear(
            nombre=nombre,
            cod_producto=codigo,
            tipo_medicion="Unidades",
            precio_compra=Decimal("1000.00"),
            es_fraccionable=False,
            es_expirable=False,
            cant_paquete=Decimal("1"),
            **clasificaciones,
        )
        for nombre, codigo in (
            ("Martillo carpintero", "MAR001"),
            ("Caja de clavos 2 pulgadas", "CLV001"),
        )
    ]


@pytest.fixture
def consulta_uno(perez, lopez, martillo_y_clavos):
    """CON-00000001: 20 MAR001 y 5 CLV001, a Pérez y a López (D-954, D-955)."""
    martillo, clavos = martillo_y_clavos
    return guardar_consulta_con_enlaces(
        1, {perez: CODIGO_PEREZ, lopez: CODIGO_LOPEZ}, [(martillo, 20), (clavos, 5)]
    )


@pytest.fixture
def consulta_grande(perez, martillo_y_clavos):
    """CON-00000002: 100.000 MAR001 y 1 CLV001, solo a Pérez (D-955)."""
    martillo, clavos = martillo_y_clavos
    return guardar_consulta_con_enlaces(2, {perez: CODIGO_PEREZ}, [(martillo, 100000), (clavos, 1)])


def ya_respondida(codigo):
    """La respuesta del enlace, respondida el 18/11/2026 a las 15:00, sin oferta."""
    RespuestaProveedor.objects.filter(codigo_enlace=huella(codigo)).update(
        estado="Respondida", fecha_hora_respuesta=en_hora(18, 15)
    )


@pytest.mark.django_db
class TestAbrirElEnlace:
    def test_un_enlace_valido(self, consulta_uno):
        """[CP-1722] paso 1"""
        with freeze_time(REFERENCIA):
            respuesta = RespuestaProveedor.abrir(CODIGO_PEREZ)

        assert respuesta == respuesta_de(CODIGO_PEREZ)
        assert respuesta.consulta.cod_consulta == "CON-00000001"
        assert [
            (item.producto.cod_producto, item.cant_solicitada)
            for item in respuesta.items.order_by("pk")
        ] == [("MAR001", 20), ("CLV001", 5)]
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO

    def test_justo_al_vencer_todavia_vale(self, consulta_uno):
        """[CP-1722] paso 2"""
        assert RespuestaProveedor.abrir(CODIGO_PEREZ, ahora=VENCE) == respuesta_de(CODIGO_PEREZ)

    @pytest.mark.parametrize("caso", ["inexistente", "no_enviado", "proveedor_de_baja"])
    def test_un_enlace_que_no_es_valido(self, consulta_uno, perez, lopez, caso):
        """[CP-1723]"""
        codigo = {"inexistente": CODIGO_INEXISTENTE, "no_enviado": CODIGO_LOPEZ}.get(
            caso, CODIGO_PEREZ
        )
        if caso == "no_enviado":
            RespuestaProveedor.objects.filter(proveedor=lopez).update(enviado=False)
        if caso == "proveedor_de_baja":
            Proveedor.objects.filter(pk=perez.pk).update(baja=True)

        with freeze_time(REFERENCIA), pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.abrir(codigo)

        assert rechazo.value.messages == [NO_VALIDO]
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO
        assert como_quedo(CODIGO_LOPEZ) == PENDIENTE_UNO

    def test_un_enlace_ya_utilizado(self, consulta_uno):
        """[CP-1724]"""
        ya_respondida(CODIGO_PEREZ)
        antes = como_quedo(CODIGO_PEREZ)

        with freeze_time(REFERENCIA), pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.abrir(CODIGO_PEREZ)

        assert rechazo.value.messages == [USADO]
        assert como_quedo(CODIGO_PEREZ) == antes

    @pytest.mark.parametrize("caso", ["pasadas_las_48_horas", "consulta_finalizada"])
    def test_un_enlace_vencido(self, consulta_uno, caso):
        """[CP-1725]"""
        ahora = VENCIDO_A
        if caso == "consulta_finalizada":
            Consulta.objects.filter(pk=consulta_uno.pk).update(estado="Finalizada")
            ahora = REFERENCIA

        with pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.abrir(CODIGO_PEREZ, ahora=ahora)

        assert rechazo.value.messages == [VENCIDO]

    def test_respondido_y_vencido(self, consulta_uno):
        """[CP-1726] paso 1"""
        ya_respondida(CODIGO_PEREZ)

        with pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.abrir(CODIGO_PEREZ, ahora=VENCIDO_A)

        assert rechazo.value.messages == [USADO]

    def test_dado_de_baja_y_respondido(self, consulta_uno, perez):
        """[CP-1726] paso 2"""
        ya_respondida(CODIGO_PEREZ)
        Proveedor.objects.filter(pk=perez.pk).update(baja=True)

        with freeze_time(REFERENCIA), pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.abrir(CODIGO_PEREZ)

        assert rechazo.value.messages == [NO_VALIDO]


@pytest.mark.django_db
class TestRegistrarLaRespuesta:
    def test_registrar_la_respuesta(self, consulta_uno):
        """[CP-1727]"""
        with freeze_time(REFERENCIA):
            devuelta = RespuestaProveedor.responder(CODIGO_PEREZ, LOS_DOS)

        assert devuelta == respuesta_de(CODIGO_PEREZ)
        assert como_quedo(CODIGO_PEREZ) == (
            "Respondida",
            REFERENCIA,
            Decimal("34502.50"),
            [
                ("MAR001", 20, True, Decimal("1500.00"), Decimal("30000.00")),
                ("CLV001", 5, True, Decimal("900.50"), Decimal("4502.50")),
            ],
        )
        assert como_quedo(CODIGO_LOPEZ) == PENDIENTE_UNO
        consulta_uno.refresh_from_db()
        assert consulta_uno.estado == "Pendiente"

    def test_un_producto_no_disponible(self, consulta_uno):
        """[CP-1728] paso 1"""
        with freeze_time(REFERENCIA):
            RespuestaProveedor.responder(CODIGO_PEREZ, SOLO_MARTILLO)

        assert como_quedo(CODIGO_PEREZ) == (
            "Respondida",
            REFERENCIA,
            Decimal("30000.00"),
            [
                ("MAR001", 20, True, Decimal("1500.00"), Decimal("30000.00")),
                ("CLV001", 5, False, None, None),
            ],
        )

    def test_sin_nada_disponible_queda_sin_oferta(self, consulta_uno):
        """[CP-1728] paso 2"""
        with freeze_time(REFERENCIA):
            RespuestaProveedor.responder(CODIGO_LOPEZ, NINGUNO)

        assert como_quedo(CODIGO_LOPEZ) == (
            "Respondida",
            REFERENCIA,
            None,
            [("MAR001", 20, False, None, None), ("CLV001", 5, False, None, None)],
        )

    def test_el_precio_de_un_no_disponible_se_ignora(self, consulta_uno):
        """[CP-1729]"""
        con_precio = dict(SOLO_MARTILLO, CLV001=(False, Decimal("900.50")))
        with freeze_time(REFERENCIA):
            RespuestaProveedor.responder(CODIGO_PEREZ, con_precio)

        estado, _, total, items = como_quedo(CODIGO_PEREZ)
        assert (estado, total) == ("Respondida", Decimal("30000.00"))
        assert items[1] == ("CLV001", 5, False, None, None)

    @pytest.mark.parametrize(
        "items, errores",
        [
            (
                {"MAR001": (True, Decimal("1500.00")), "CLV001": (None, None)},
                {"CLV001": [SIN_DISPONIBILIDAD]},
            ),
            ({"MAR001": (True, Decimal("1500.00"))}, {"CLV001": [SIN_DISPONIBILIDAD]}),
            ({"MAR001": (True, None), "CLV001": (False, None)}, {"MAR001": [SIN_PRECIO]}),
            (
                {"MAR001": (True, Decimal("0.00")), "CLV001": (False, None)},
                {"MAR001": [PRECIO_NO_POSITIVO]},
            ),
            (
                {"MAR001": (True, Decimal("-1.00")), "CLV001": (False, None)},
                {"MAR001": [PRECIO_NO_POSITIVO]},
            ),
            (
                {"MAR001": (True, Decimal("10.555")), "CLV001": (False, None)},
                {"MAR001": [PRECIO_DECIMALES]},
            ),
            (
                {"MAR001": (True, Decimal("100000000.00")), "CLV001": (False, None)},
                {"MAR001": [PRECIO_MAXIMO]},
            ),
        ],
        ids=[
            "sin_disponibilidad",
            "falta_un_producto",
            "sin_precio",
            "precio_cero",
            "precio_negativo",
            "tres_decimales",
            "precio_mayor_al_maximo",
        ],
    )
    def test_los_datos_que_no_se_aceptan(self, consulta_uno, items, errores):
        """[CP-1730]"""
        with freeze_time(REFERENCIA), pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.responder(CODIGO_PEREZ, items)

        assert errores_de(rechazo.value) == errores
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO

    @pytest.mark.parametrize(
        "items, errores",
        [
            (
                {"MAR001": (True, Decimal("1000.00")), "CLV001": (False, None)},
                {"MAR001": [TOTAL_MAXIMO]},
            ),
            (
                {"MAR001": (True, Decimal("999.99")), "CLV001": (True, Decimal("1000.00"))},
                {"__all__": [SUMA_MAXIMA]},
            ),
        ],
        ids=["total_de_un_producto", "suma_de_la_respuesta"],
    )
    def test_los_totales_que_superan_el_maximo(self, consulta_grande, items, errores):
        """[CP-1731] pasos 1 y 2"""
        with freeze_time(REFERENCIA), pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.responder(CODIGO_PEREZ, items)

        assert errores_de(rechazo.value) == errores
        assert como_quedo(CODIGO_PEREZ) == sin_responder([("MAR001", 100000), ("CLV001", 1)])

    def test_la_suma_justo_en_el_maximo(self, consulta_grande):
        """[CP-1731] paso 3"""
        items = {"MAR001": (True, Decimal("999.99")), "CLV001": (True, Decimal("999.99"))}
        with freeze_time(REFERENCIA):
            RespuestaProveedor.responder(CODIGO_PEREZ, items)

        assert como_quedo(CODIGO_PEREZ) == (
            "Respondida",
            REFERENCIA,
            Decimal("99999999.99"),
            [
                ("MAR001", 100000, True, Decimal("999.99"), Decimal("99999000.00")),
                ("CLV001", 1, True, Decimal("999.99"), Decimal("999.99")),
            ],
        )

    def test_con_un_enlace_no_enviado(self, consulta_uno, lopez):
        """[CP-1732] paso 1"""
        RespuestaProveedor.objects.filter(proveedor=lopez).update(enviado=False)

        with freeze_time(REFERENCIA), pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.responder(CODIGO_LOPEZ, NINGUNO)

        assert rechazo.value.messages == [NO_VALIDO]
        assert como_quedo(CODIGO_LOPEZ) == PENDIENTE_UNO

    def test_con_un_enlace_vencido(self, consulta_uno):
        """[CP-1732] paso 2"""
        with freeze_time(VENCIDO_A), pytest.raises(ValidationError) as rechazo:
            RespuestaProveedor.responder(CODIGO_PEREZ, NINGUNO)

        assert rechazo.value.messages == [VENCIDO]
        assert como_quedo(CODIGO_PEREZ) == PENDIENTE_UNO

    def test_con_un_enlace_ya_usado(self, consulta_uno):
        """[CP-1732] paso 3"""
        with freeze_time(REFERENCIA):
            RespuestaProveedor.responder(CODIGO_PEREZ, SOLO_MARTILLO)
            primera = como_quedo(CODIGO_PEREZ)
            with pytest.raises(ValidationError) as rechazo:
                RespuestaProveedor.responder(CODIGO_PEREZ, NINGUNO)

        assert rechazo.value.messages == [USADO]
        assert como_quedo(CODIGO_PEREZ) == primera
        assert primera[2] == Decimal("30000.00")


@pytest.mark.django_db(transaction=True)
class TestRespuestasSimultaneas:
    def test_dos_respuestas_con_el_mismo_enlace(self, consulta_uno):
        """[CP-1733]"""
        with freeze_time(REFERENCIA):
            with transaction.atomic():
                RespuestaProveedor.responder(CODIGO_PEREZ, SOLO_MARTILLO)
                hilo, salida = en_otra_conexion(
                    lambda: RespuestaProveedor.responder(CODIGO_PEREZ, NINGUNO)
                )
                hilo.join(timeout=2)
                esperaba = hilo.is_alive()
            hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [USADO]
        estado, _, total, items = como_quedo(CODIGO_PEREZ)
        assert (estado, total) == ("Respondida", Decimal("30000.00"))
        assert items[0] == ("MAR001", 20, True, Decimal("1500.00"), Decimal("30000.00"))


# ############################################################################
# 21. EL CIERRE Y EL ANÁLISIS DE LA CONSULTA — CU-34, RF-07, D-975 a D-980
# ############################################################################

LISTAS = "Respuestas de consulta listas"
FINALIZADA_ANUNCIO = "Consulta finalizada"
NO_SE_PUEDE_FINALIZAR = "La consulta ya no se puede finalizar: no está respondida."

# Lo que responde cada proveedor: por código de producto, el precio unitario
# (None: no disponible).
OFERTA_LOPEZ = {"MAR001": Decimal("1400.00"), "CLV001": Decimal("950.00")}
OFERTA_PEREZ = {"MAR001": Decimal("1500.00"), "CLV001": Decimal("900.50")}
OFERTA_AGUIRRE = {"MAR001": Decimal("1000.00"), "CLV001": None}
SIN_NADA = {"MAR001": None, "CLV001": None}


def codigo_de(consulta, proveedor):
    """El código del enlace del proveedor en la consulta (la prueba lo conoce)."""
    return f"{consulta.cod_consulta}-{proveedor.pk}-enlace-de-prueba-0123456789abcdef"


def consulta_a(usuario, proveedores, productos, numero=1, sin_correo=(), automatica=False):
    """
    Guarda directamente en la base la consulta pendiente CON-<numero> del
    usuario, creada el 18/11/2026 a las 10:30 (vence a las 48 horas), con esos
    productos y cantidades, a esos proveedores; a los de sin_correo no les
    llegó el correo.
    """
    cambios = {"fecha_hora_creacion": en_hora(18, 10, 30), "fecha_hora_expiracion": VENCE}
    if automatica:
        cambios.update(usuario=None, es_automatica=True, mensaje="")
    consulta = Consulta.objects.create(**datos_consulta(usuario, numero=numero, **cambios))
    for proveedor in proveedores:
        respuesta = RespuestaProveedor.objects.create(
            **datos_respuesta(
                proveedor,
                consulta,
                codigo_enlace=huella(codigo_de(consulta, proveedor)),
                enviado=proveedor not in sin_correo,
            )
        )
        for producto, cantidad in productos:
            ItemConsulta.objects.create(
                respuesta=respuesta, producto=producto, cant_solicitada=cantidad
            )
    return consulta


def responde(consulta, proveedor, precios):
    """El proveedor responde por su enlace, el 19/11/2026 a las 9."""
    with freeze_time(REFERENCIA):
        RespuestaProveedor.responder(
            codigo_de(consulta, proveedor),
            {codigo: (precio is not None, precio) for codigo, precio in precios.items()},
        )


def estado_de(consulta):
    consulta.refresh_from_db()
    return consulta.estado


def nombres(proveedores):
    return [proveedor.nombre_proveedor for proveedor in proveedores]


def correos_de_respuestas():
    from django.core import mail

    return [c for c in mail.outbox if c.subject.startswith("Respuestas de la consulta")]


@pytest.fixture
def avisados():
    """Oyente de prueba en el anuncio de operaciones."""
    from apps.comun.operaciones import operacion_realizada

    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def gerente_de_la_consulta(db):
    from django.core import mail

    mail.outbox.clear()
    return crear_usuario(roles=Rol.objects.filter(pk=1), correo_usuario="gerente@gama.com")


@pytest.fixture
def con_dos(gerente_de_la_consulta, perez, lopez, martillo_y_clavos):
    """CON-00000001: 20 MAR001 y 5 CLV001, a Pérez y a López, con los correos enviados."""
    martillo, clavos = martillo_y_clavos
    return consulta_a(gerente_de_la_consulta, [perez, lopez], [(martillo, 20), (clavos, 5)])


@pytest.fixture
def cinco(perez, lopez):
    """Los cinco proveedores del análisis (y Molina, para el correo que no salió)."""
    return {
        "perez": perez,
        "lopez": lopez,
        "aguirre": guardar_proveedor("Aguirre Hnos.", "ventas@aguirre.com"),
        "sosa": guardar_proveedor("Sosa Herramientas", "ventas@sosa.com"),
        "ruiz": guardar_proveedor("Ruiz Materiales", "ventas@ruiz.com"),
        "molina": guardar_proveedor("Molina Hnos.", "ventas@molina.com"),
    }


@pytest.fixture
def con_cinco(gerente_de_la_consulta, cinco, martillo_y_clavos):
    """
    CON-00000001 a los cinco; ya respondieron López, Pérez, Aguirre y Sosa (sin
    nada); Ruiz no respondió.
    """
    martillo, clavos = martillo_y_clavos
    proveedores = [cinco[c] for c in ("perez", "lopez", "aguirre", "sosa", "ruiz")]
    consulta = consulta_a(gerente_de_la_consulta, proveedores, [(martillo, 20), (clavos, 5)])
    responde(consulta, cinco["lopez"], OFERTA_LOPEZ)
    responde(consulta, cinco["perez"], OFERTA_PEREZ)
    responde(consulta, cinco["aguirre"], OFERTA_AGUIRRE)
    responde(consulta, cinco["sosa"], SIN_NADA)
    return consulta


class TestElCierreDeLaConsulta:
    def test_se_cierra_al_responder_el_ultimo(
        self, con_dos, perez, lopez, avisados, django_capture_on_commit_callbacks
    ):
        """[CP-1794]"""
        with django_capture_on_commit_callbacks(execute=True):
            responde(con_dos, perez, OFERTA_PEREZ)
        assert estado_de(con_dos) == "Pendiente"
        assert [a for a in avisados if a["operacion"] == LISTAS] == []

        with django_capture_on_commit_callbacks(execute=True):
            responde(con_dos, lopez, OFERTA_LOPEZ)

        assert estado_de(con_dos) == "Respondida"
        assert [(a["usuario"], a["detalle"]) for a in avisados if a["operacion"] == LISTAS] == [
            (None, "CON-00000001: respondieron 2 de 2 proveedores")
        ]
        [correo] = correos_de_respuestas()
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Respuestas de la consulta CON-00000001"
        assert "La mejor oferta es de López Herramientas ($ 32.750,00, 2 de 2" in correo.body

    def test_no_se_espera_a_un_proveedor_sin_correo(
        self, gerente_de_la_consulta, perez, lopez, martillo_y_clavos, avisados
    ):
        """[CP-1795]"""
        martillo, clavos = martillo_y_clavos
        consulta = consulta_a(
            gerente_de_la_consulta,
            [perez, lopez],
            [(martillo, 20), (clavos, 5)],
            sin_correo=[lopez],
        )

        responde(consulta, perez, OFERTA_PEREZ)

        assert estado_de(consulta) == "Respondida"
        assert [a["detalle"] for a in avisados if a["operacion"] == LISTAS] == [
            "CON-00000001: respondieron 1 de 1 proveedores"
        ]
        analisis = consulta.analisis()
        assert nombres(analisis["no_enviados"]) == ["López Herramientas"]
        assert analisis["no_respondieron"] == []
        assert (analisis["respondieron"], analisis["consultados"]) == (1, 1)

    def test_sin_ofertas_se_finaliza_sola(
        self, con_dos, perez, lopez, avisados, django_capture_on_commit_callbacks
    ):
        """[CP-1796]"""
        with django_capture_on_commit_callbacks(execute=True):
            responde(con_dos, perez, SIN_NADA)
            responde(con_dos, lopez, SIN_NADA)

        assert estado_de(con_dos) == "Finalizada"
        assert [a["detalle"] for a in avisados if a["operacion"] == LISTAS] == [
            "CON-00000001: ningún proveedor tiene los productos disponibles"
        ]
        [correo] = correos_de_respuestas()
        assert (
            "Las respuestas de la consulta CON-00000001 están listas: ningún proveedor tiene los "
            "productos disponibles."
        ) in correo.body

    def test_a_las_48_horas(
        self, con_dos, perez, avisados, gerente_de_la_consulta, martillo_y_clavos
    ):
        """[CP-1797]"""
        responde(con_dos, perez, OFERTA_PEREZ)

        Consulta.cerrar_vencidas(ahora=VENCE)
        assert estado_de(con_dos) == "Pendiente"

        Consulta.cerrar_vencidas(ahora=VENCIDO_A)
        assert estado_de(con_dos) == "Respondida"
        assert [a["detalle"] for a in avisados if a["operacion"] == LISTAS] == [
            "CON-00000001: respondieron 1 de 2 proveedores"
        ]

    def test_a_las_48_horas_sin_respuestas(
        self, gerente_de_la_consulta, perez, lopez, martillo_y_clavos, avisados
    ):
        """[CP-1797] paso 3"""
        martillo, clavos = martillo_y_clavos
        consulta = consulta_a(
            gerente_de_la_consulta, [perez, lopez], [(martillo, 20), (clavos, 5)], numero=2
        )

        Consulta.cerrar_vencidas(ahora=VENCIDO_A)

        assert estado_de(consulta) == "Finalizada"
        assert [a["detalle"] for a in avisados if a["operacion"] == LISTAS] == [
            "CON-00000002: ningún proveedor tiene los productos disponibles"
        ]

    def test_las_que_no_se_cierran(
        self, gerente_de_la_consulta, perez, lopez, martillo_y_clavos, avisados
    ):
        """[CP-1798]"""
        martillo, clavos = martillo_y_clavos
        productos = [(martillo, 20), (clavos, 5)]
        otras = [
            consulta_a(gerente_de_la_consulta, [perez, lopez], productos, numero=numero)
            for numero in (2, 3, 4)
        ]
        for consulta, estado in zip(otras, ("Finalizada", "Errónea", "Respondida")):
            Consulta.objects.filter(pk=consulta.pk).update(estado=estado)
        reciente = Consulta.objects.create(
            **datos_consulta(
                gerente_de_la_consulta,
                numero=5,
                fecha_hora_creacion=en_hora(19, 9),
                fecha_hora_expiracion=en_hora(21, 9),
            )
        )

        Consulta.cerrar_vencidas(ahora=VENCIDO_A)

        assert [estado_de(c) for c in otras + [reciente]] == [
            "Finalizada",
            "Errónea",
            "Respondida",
            "Pendiente",
        ]
        assert avisados == []
        assert correos_de_respuestas() == []


class TestElAnalisis:
    def test_el_analisis(self, con_cinco, cinco):
        """[CP-1799] paso 1"""
        analisis = con_cinco.analisis()

        assert [
            (oferta["proveedor"].nombre_proveedor, oferta["disponibles"], oferta["total"])
            for oferta in analisis["ofertas"]
        ] == [
            ("López Herramientas", 2, Decimal("32750.00")),
            ("Distribuidora Pérez S.R.L.", 2, Decimal("34502.50")),
            ("Aguirre Hnos.", 1, Decimal("20000.00")),
        ]
        assert nombres(analisis["sin_oferta"]) == ["Sosa Herramientas"]
        assert nombres(analisis["no_respondieron"]) == ["Ruiz Materiales"]
        assert analisis["no_enviados"] == []
        assert (analisis["respondieron"], analisis["consultados"]) == (4, 5)

    def test_el_empate_por_nombre(self, gerente_de_la_consulta, cinco, martillo_y_clavos):
        """[CP-1799] paso 2"""
        martillo, clavos = martillo_y_clavos
        consulta = consulta_a(
            gerente_de_la_consulta,
            [cinco["lopez"], cinco["aguirre"]],
            [(martillo, 20), (clavos, 5)],
        )
        responde(consulta, cinco["lopez"], OFERTA_LOPEZ)
        responde(consulta, cinco["aguirre"], OFERTA_LOPEZ)

        assert [o["proveedor"].nombre_proveedor for o in consulta.analisis()["ofertas"]] == [
            "Aguirre Hnos.",
            "López Herramientas",
        ]


class TestFinalizarLaConsulta:
    def test_finalizar(self, con_dos, perez, lopez, gerente_de_la_consulta, avisados):
        """[CP-1800]"""
        responde(con_dos, perez, OFERTA_PEREZ)
        responde(con_dos, lopez, OFERTA_LOPEZ)
        avisados.clear()

        con_dos.finalizar(gerente_de_la_consulta)

        assert estado_de(con_dos) == "Finalizada"
        assert [(a["operacion"], a["detalle"], a["usuario"]) for a in avisados] == [
            (FINALIZADA_ANUNCIO, "CON-00000001", gerente_de_la_consulta)
        ]
        avisados.clear()
        with pytest.raises(ValidationError) as rechazo:
            con_dos.finalizar(gerente_de_la_consulta)
        assert rechazo.value.messages == [NO_SE_PUEDE_FINALIZAR]
        assert avisados == []

    def test_respondida_cuenta_como_pendiente(self, con_dos, perez, lopez, gerente_de_la_consulta):
        """[CP-1801]"""
        from apps.proveedores.servicios import producto_en_consulta_pendiente

        responde(con_dos, perez, OFERTA_PEREZ)
        responde(con_dos, lopez, OFERTA_LOPEZ)
        martillo = ItemConsulta.objects.filter(respuesta__consulta=con_dos).first().producto
        assert estado_de(con_dos) == "Respondida"

        assert [c.cod_consulta for c in perez.consultas_pendientes()] == ["CON-00000001"]
        assert producto_en_consulta_pendiente(martillo) is True

        con_dos.finalizar(gerente_de_la_consulta)

        assert list(perez.consultas_pendientes()) == []
        assert producto_en_consulta_pendiente(martillo) is False


class TestLaTareaYElCorreo:
    def test_la_tarea_programada(self, con_dos, perez):
        """[CP-1802]"""
        from celery.schedules import crontab
        from django.conf import settings

        from apps.proveedores.tasks import cerrar_consultas_vencidas

        responde(con_dos, perez, OFERTA_PEREZ)

        with freeze_time(VENCIDO_A):
            cerrar_consultas_vencidas()

        assert estado_de(con_dos) == "Respondida"
        programada = settings.CELERY_BEAT_SCHEDULE["cerrar-consultas-vencidas"]
        assert programada["task"] == "apps.proveedores.tasks.cerrar_consultas_vencidas"
        assert programada["schedule"] == crontab(minute=0)

    def test_el_correo(self, con_cinco, django_capture_on_commit_callbacks):
        """[CP-1803] paso 1"""
        with django_capture_on_commit_callbacks(execute=True):
            Consulta.cerrar_vencidas(ahora=VENCIDO_A)

        [correo] = correos_de_respuestas()
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Respuestas de la consulta CON-00000001"
        assert correo.body.strip() == (
            "Las respuestas de la consulta CON-00000001 están listas: respondieron 4 de 5 "
            "proveedores. La mejor oferta es de López Herramientas ($ 32.750,00, 2 de 2 productos "
            "disponibles). Podés ver el análisis en la pestaña de consultas de disponibilidad.\n\n"
            "-Gama"
        )

    def test_el_correo_de_una_automatica(
        self, gerente_de_la_consulta, perez, martillo_y_clavos, django_capture_on_commit_callbacks
    ):
        """[CP-1803] paso 2"""
        martillo, clavos = martillo_y_clavos
        consulta = consulta_a(
            None, [perez], [(martillo, 20), (clavos, 5)], numero=2, automatica=True
        )

        with django_capture_on_commit_callbacks(execute=True):
            responde(consulta, perez, OFERTA_PEREZ)

        assert [c.to for c in correos_de_respuestas()] == [["gerente@gama.com"]]

    def test_si_falla_el_correo(
        self, con_cinco, settings, caplog, django_capture_on_commit_callbacks
    ):
        """[CP-1803] paso 3"""
        settings.EMAIL_BACKEND = "apps.proveedores.tests.test_vistas_catalogo.EnvioQueFalla"

        with django_capture_on_commit_callbacks(execute=True):
            Consulta.cerrar_vencidas(ahora=VENCIDO_A)

        assert estado_de(con_cinco) == "Respondida"
        assert "CON-00000001" in caplog.text

    def test_el_correo_con_uno_que_no_recibio_la_consulta(
        self, gerente_de_la_consulta, cinco, martillo_y_clavos, django_capture_on_commit_callbacks
    ):
        """[CP-1803] paso 4"""
        martillo, clavos = martillo_y_clavos
        proveedores = [cinco[c] for c in ("perez", "lopez", "molina")]
        consulta = consulta_a(
            gerente_de_la_consulta,
            proveedores,
            [(martillo, 20), (clavos, 5)],
            sin_correo=[cinco["molina"]],
        )
        responde(consulta, cinco["perez"], OFERTA_PEREZ)

        with django_capture_on_commit_callbacks(execute=True):
            responde(consulta, cinco["lopez"], OFERTA_LOPEZ)

        [correo] = correos_de_respuestas()
        assert "No se les pudo enviar el correo de la consulta: Molina Hnos." in correo.body


@pytest.mark.django_db(transaction=True)
class TestDosCierresSimultaneos:
    def test_se_cierra_una_sola_vez(self, con_dos, perez, avisados):
        """[CP-1804]"""
        responde(con_dos, perez, OFERTA_PEREZ)

        with transaction.atomic():
            Consulta.objects.get(pk=con_dos.pk).cerrar(ahora=VENCIDO_A)
            hilo, salida = en_otra_conexion(
                lambda: Consulta.objects.get(pk=con_dos.pk).cerrar(ahora=VENCIDO_A)
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in salida
        assert estado_de(con_dos) == "Respondida"
        assert len([a for a in avisados if a["operacion"] == LISTAS]) == 1
        assert len(correos_de_respuestas()) == 1


# ############################################################################
# 24. LA BAJA DEL PROVEEDOR CON UN PEDIDO REAL — CU-30, D-998
# ############################################################################


def pedido_real(proveedor, producto, numero, **cambios):
    """Guarda directamente en la base un pedido manual con 20 unidades del producto."""
    from apps.pedidos.models import ItemPedido, Pedido

    datos = {
        "cod_pedido": f"PED-{numero:08d}",
        "usuario": crear_usuario(roles=Rol.objects.filter(pk=1)),
        "proveedor": proveedor,
        "estado_pedido": "Pendiente",
        "fecha_hora_creacion": en_hora(19, 9),
    }
    datos.update(cambios)
    pedido = Pedido.objects.create(**datos)
    ItemPedido.objects.create(
        pedido=pedido, producto=producto, cantidad=20, precio_total_compra=Decimal("190000.00")
    )
    return pedido


class TestLaBajaConUnPedidoReal:
    def test_la_baja_del_proveedor_con_un_pedido_pendiente_real(
        self, perez, lopez, martillo_y_clavos
    ):
        """[CP-1852]"""
        martillo, _ = martillo_y_clavos
        pedido_real(perez, martillo, 1)
        pedido_real(
            lopez,
            martillo,
            2,
            estado_pedido="Recibido",
            fecha_hora_finalizacion=en_hora(19, 15),
        )

        with pytest.raises(ValidationError) as rechazo:
            perez.dar_baja()
        lopez.dar_baja()

        assert rechazo.value.messages == [
            "El proveedor tiene pedidos o consultas de disponibilidad pendientes: PED-00000001."
        ]
        perez.refresh_from_db()
        lopez.refresh_from_db()
        assert (perez.baja, lopez.baja) == (False, True)


# ############################################################################
# 25. LA CONSULTA AUTOMÁTICA — CU-35, RF-03, DEP-05, D-1036 a D-1039
# ############################################################################

REPOSICION = "Reposición automática"
AHORA_REPOSICION = en_hora(20, 10)


def guardar_catalogo(proveedor, filas):
    """El catálogo del proveedor, con esas filas: (código del proveedor, nombre, código del sistema, precio)."""
    from apps.proveedores.models import CatalogoPrecios, ItemCatalogoPrecios

    catalogo = CatalogoPrecios.objects.create(proveedor=proveedor)
    for codigo, nombre, cod_producto, precio in filas:
        ItemCatalogoPrecios.objects.create(
            catalogo=catalogo,
            cod_prod_prov=codigo,
            nombre_producto=nombre,
            cod_producto=cod_producto,
            precio_compra=Decimal(precio),
        )


def reposiciones(avisados):
    """Los anuncios de la reposición automática: (detalle, éxito)."""
    return [(a["detalle"], a["exito"]) for a in avisados if a["operacion"] == REPOSICION]


def correos_de_consulta():
    from django.core import mail

    return [c for c in mail.outbox if c.subject.startswith("Consulta de disponibilidad")]


@pytest.fixture
def para_reponer(perez, lopez, gomez, gerente_de_la_consulta):
    """
    MAR001 "Martillo carpintero" (stock 5, umbral 10, reposición 50), CLV001 y
    PIN001 (stock 0, umbral 5, reposición 30). Pérez con LT-01 (MAR001,
    9500,00); López con LH-9 (MAR001, 9800,00); Aguirre con A-7 (MAR001, 0,00);
    Sosa solo con S-2 (CLV001); Gómez, dado de baja, con G-1 (MAR001).
    """
    FormulaCalculo.obtener_formula()
    clasificaciones = {
        "marca": Marca.objects.create(nombre="Stanley"),
        "modelo": Modelo.objects.create(nombre="STHT"),
        "categoria": Categoria.objects.create(nombre="Herramientas"),
        "tamano": Tamano.objects.create(nombre="Mediano"),
    }
    comunes = {
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "es_fraccionable": False,
        "es_expirable": False,
        "cant_paquete": Decimal("1"),
        **clasificaciones,
    }
    productos = {
        "martillo": ProductoEmpaquetado.crear(
            nombre="Martillo carpintero",
            cod_producto="MAR001",
            cant_stock=Decimal("5"),
            umbral_minimo=10,
            cant_reposicion=50,
            **comunes,
        ),
        "clavos": ProductoEmpaquetado.crear(
            nombre="Caja de clavos 2 pulgadas", cod_producto="CLV001", **comunes
        ),
        "pintura": ProductoEmpaquetado.crear(
            nombre="Pintura látex interior 4 L",
            cod_producto="PIN001",
            cant_stock=Decimal("0"),
            umbral_minimo=5,
            cant_reposicion=30,
            **comunes,
        ),
    }
    aguirre = guardar_proveedor("Aguirre Hnos.", "ventas@aguirre.com")
    sosa = guardar_proveedor("Sosa Herramientas", "ventas@sosa.com")
    guardar_catalogo(perez, [("LT-01", "Martillo carpintero", "MAR001", "9500.00")])
    guardar_catalogo(lopez, [("LH-9", "Martillo carpintero", "MAR001", "9800.00")])
    guardar_catalogo(aguirre, [("A-7", "Martillo de carpintero", "MAR001", "0.00")])
    guardar_catalogo(sosa, [("S-2", "Caja de clavos", "CLV001", "1200.00")])
    guardar_catalogo(gomez, [("G-1", "Martillo carpintero", "MAR001", "9000.00")])
    return {
        **productos,
        "perez": perez,
        "lopez": lopez,
        "aguirre": aguirre,
        "sosa": sosa,
        "gomez": gomez,
        "gerente": gerente_de_la_consulta,
    }


def pedido_de(datos, numero=1, **cambios):
    """Un pedido de MAR001 a Pérez, de la gerente (salvo otro usuario), guardado en la base."""
    cambios.setdefault("usuario", datos["gerente"])
    return pedido_real(datos["perez"], datos["martillo"], numero, **cambios)


class TestLaConsultaAutomatica:
    def test_la_consulta_automatica(
        self, para_reponer, avisados, settings, django_capture_on_commit_callbacks
    ):
        """[CP-1942]"""
        settings.URL_DEL_SISTEMA = "http://gama.prueba"
        with freeze_time(AHORA_REPOSICION), django_capture_on_commit_callbacks(execute=True):
            consulta = Consulta.consulta_automatica(para_reponer["martillo"])

        consulta.refresh_from_db()
        assert (
            consulta.cod_consulta,
            consulta.es_automatica,
            consulta.usuario,
            consulta.mensaje,
            consulta.estado,
            consulta.fecha_hora_creacion,
            consulta.fecha_hora_expiracion,
        ) == (
            "CON-00000001",
            True,
            None,
            "",
            "Pendiente",
            AHORA_REPOSICION,
            en_hora(22, 10),
        )
        respuestas = consulta.respuestas.order_by("proveedor__nombre_proveedor")
        assert [r.proveedor.nombre_proveedor for r in respuestas] == [
            "Aguirre Hnos.",
            "Distribuidora Pérez S.R.L.",
            "López Herramientas",
        ]
        assert all(r.enviado for r in respuestas)
        assert [
            (item.producto.cod_producto, item.cant_solicitada)
            for item in ItemConsulta.objects.filter(respuesta__consulta=consulta)
        ] == [("MAR001", 50)] * 3

        correos = correos_de_consulta()
        assert sorted(c.to[0] for c in correos) == [
            "contacto@lopez.com",
            "ventas@aguirre.com",
            "ventas@perez.com.ar",
        ]
        for correo in correos:
            assert correo.subject == "Consulta de disponibilidad CON-00000001"
            lineas = [linea for linea in correo.body.splitlines() if linea.strip()]
            assert lineas[1:3] == [
                "Gama necesita reponer el siguiente producto:",
                "- Martillo carpintero (MAR001): 50",
            ]
            assert "Productos consultados:" not in correo.body
            assert "http://gama.prueba/proveedores/responder/" in correo.body
        assert reposiciones(avisados) == [
            ("CON-00000001: Martillo carpintero (MAR001), 50 unidades", True)
        ]

    @pytest.mark.parametrize(
        "situacion, se_inicia",
        [
            ("pedido-manual", False),
            ("pedido-automatico", False),
            ("consulta-automatica-pendiente", False),
            ("consulta-automatica-respondida", False),
            ("consulta-manual", True),
            ("pedido-recibido", True),
        ],
    )
    def test_cuando_no_se_inicia(
        self, para_reponer, avisados, django_capture_on_commit_callbacks, situacion, se_inicia
    ):
        """[CP-1943]"""
        martillo = para_reponer["martillo"]
        if situacion == "pedido-manual":
            pedido_de(para_reponer)
        elif situacion == "pedido-automatico":
            pedido_de(para_reponer, usuario=None, es_automatico=True)
        elif situacion == "pedido-recibido":
            pedido_de(
                para_reponer, estado_pedido="Recibido", fecha_hora_finalizacion=en_hora(19, 15)
            )
        elif situacion == "consulta-manual":
            consulta_a(para_reponer["gerente"], [para_reponer["perez"]], [(martillo, 20)])
        else:
            consulta = consulta_a(None, [para_reponer["perez"]], [(martillo, 50)], automatica=True)
            if situacion == "consulta-automatica-respondida":
                Consulta.objects.filter(pk=consulta.pk).update(estado="Respondida")
        antes = Consulta.objects.count()

        with freeze_time(AHORA_REPOSICION), django_capture_on_commit_callbacks(execute=True):
            Consulta.consulta_automatica(martillo)

        assert Consulta.objects.count() == antes + (1 if se_inicia else 0)
        assert bool(correos_de_consulta()) is se_inicia
        assert bool(reposiciones(avisados)) is se_inicia
        if se_inicia:
            nueva = Consulta.objects.order_by("-pk").first()
            assert nueva.es_automatica is True
            assert nueva.cod_consulta == ("CON-00000002" if antes else "CON-00000001")

    def test_ningun_proveedor_tiene_el_producto(
        self, para_reponer, avisados, django_capture_on_commit_callbacks
    ):
        """[CP-1944]"""
        with django_capture_on_commit_callbacks(execute=True):
            Consulta.consulta_automatica(para_reponer["pintura"])

        assert Consulta.objects.count() == 0
        assert correos_de_consulta() == []
        assert reposiciones(avisados) == [
            (
                "No se pudo iniciar la reposición de Pintura látex interior 4 L (PIN001): "
                "ningún proveedor lo tiene en su catálogo.",
                False,
            )
        ]

    def test_el_punto_de_contacto(self, para_reponer, django_capture_on_commit_callbacks):
        """[CP-1946]"""
        from apps.proveedores.servicios import iniciar_reposicion_automatica

        with django_capture_on_commit_callbacks(execute=True):
            iniciar_reposicion_automatica(para_reponer["martillo"])

        consulta = Consulta.objects.get()
        assert (consulta.es_automatica, consulta.estado) == (True, "Pendiente")
        assert sorted(
            consulta.respuestas.values_list("proveedor__nombre_proveedor", flat=True)
        ) == ["Aguirre Hnos.", "Distribuidora Pérez S.R.L.", "López Herramientas"]
        assert set(
            ItemConsulta.objects.filter(respuesta__consulta=consulta).values_list(
                "producto__cod_producto", "cant_solicitada"
            )
        ) == {("MAR001", 50)}


@pytest.mark.django_db(transaction=True)
class TestDosReposicionesAlMismoTiempo:
    def test_dos_reposiciones_al_mismo_tiempo(self, para_reponer, avisados):
        """[CP-1945]"""
        martillo = para_reponer["martillo"]

        def reponer():
            return Consulta.consulta_automatica(ProductoEmpaquetado.objects.get(pk=martillo.pk))

        with transaction.atomic():
            reponer()
            hilo, salida = en_otra_conexion(reponer)
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in salida
        assert list(Consulta.objects.values_list("cod_consulta", flat=True)) == ["CON-00000001"]
        assert set(
            ItemConsulta.objects.values_list("producto__cod_producto", "cant_solicitada")
        ) == {("MAR001", 50)}
        assert len(reposiciones(avisados)) == 1


class TestElRecorridoDeLaConsultaAutomatica:
    def test_recorrido_completo_de_la_consulta_automatica(
        self, para_reponer, avisados, settings, django_capture_on_commit_callbacks
    ):
        """[CP-1947]"""
        import re

        from django.test import Client
        from django.urls import reverse

        settings.URL_DEL_SISTEMA = "http://gama.prueba"
        martillo = para_reponer["martillo"]
        ProductoEmpaquetado.objects.filter(pk=martillo.pk).update(cant_stock=Decimal("12"))
        empleado = crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")
        navegador = Client()

        with freeze_time(AHORA_REPOSICION):
            navegador.force_login(empleado)

            # Paso 1: el umbral a 20 y "Sí" a la pregunta por la reposición.
            confirmar = navegador.post(
                reverse("inventario:aplicar_umbral", args=[martillo.pk]),
                {"umbral_minimo": "20"},
                HTTP_HX_REQUEST="true",
            )
            assert "desea iniciar la reposición" in confirmar.content.decode().lower()
            with django_capture_on_commit_callbacks(execute=True):
                reponer = navegador.post(
                    reverse("inventario:iniciar_reposicion_desde_umbral", args=[martillo.pk]),
                    HTTP_HX_REQUEST="true",
                )
            assert reponer.headers.get("HX-Refresh") == "true"
            correos = correos_de_consulta()
            assert sorted(c.to[0] for c in correos) == [
                "contacto@lopez.com",
                "ventas@aguirre.com",
                "ventas@perez.com.ar",
            ]
            for correo in correos:
                assert "Gama necesita reponer el siguiente producto:" in correo.body
                assert "- Martillo carpintero (MAR001): 50" in correo.body
            assert reposiciones(avisados) == [
                ("CON-00000001: Martillo carpintero (MAR001), 50 unidades", True)
            ]

            # Paso 2: la pestaña de las consultas (y su "Ver consulta", que dice
            # que es automática).
            pestana = navegador.get(reverse("proveedores:consultas")).content.decode().lower()
            fila = next(
                f for f in re.findall(r"<tr\b.*?</tr>", pestana, re.S) if "con-00000001" in f
            )
            assert "pendiente" in re.sub(r"<[^>]+>", " ", fila)
            consulta = Consulta.objects.get()
            assert f'hx-get="{reverse("proveedores:ver_consulta", args=[consulta.pk])}"' in fila
            ventana = navegador.get(
                reverse("proveedores:ver_consulta", args=[consulta.pk]), HTTP_HX_REQUEST="true"
            ).content.decode()
            assert "(automática)" in ventana

            # Paso 3: Pérez abre el enlace de su correo.
            del_correo = next(c for c in correos if c.to == ["ventas@perez.com.ar"])
            enlace = re.search(
                r"http://gama\.prueba(/proveedores/responder/[^/\s]+/)", del_correo.body
            )
            pagina = Client().get(enlace.group(1))

        from .test_vistas_respuesta import tabla

        assert [fila[:2] for fila in tabla(pagina).filas] == [
            ["Martillo carpintero (MAR001)", "50"]
        ]


# ############################################################################
# 26. EL CIERRE DE LA CONSULTA AUTOMÁTICA — CU-34 secuencias alternativas 1b y
#     2, CU-102, D-1040, D-1041
# ############################################################################


def pedido_automatico(avisados):
    """Los anuncios del pedido automático: (detalle, éxito)."""
    return [
        (a["detalle"], a["exito"])
        for a in avisados
        if a["operacion"] == "Pedido de reposición automática"
    ]


@pytest.fixture
def a_perez_y_lopez(para_reponer):
    """
    Arma CON-00000001 (automática o manual de la gerente), Pendiente, a Pérez y
    López, con 50 MAR001, con los correos enviados.
    """

    def armar(automatica=True):
        usuario = None if automatica else para_reponer["gerente"]
        return consulta_a(
            usuario,
            [para_reponer["perez"], para_reponer["lopez"]],
            [(para_reponer["martillo"], 50)],
            automatica=automatica,
        )

    return armar


class TestElCierreDeLaConsultaAutomatica:
    def test_el_cierre_con_ofertas_pide_el_pedido_automatico(
        self, para_reponer, a_perez_y_lopez, avisados, django_capture_on_commit_callbacks
    ):
        """[CP-1951]"""
        from django.core import mail

        from apps.pedidos.models import Pedido

        consulta = a_perez_y_lopez()
        responde(consulta, para_reponer["lopez"], {"MAR001": Decimal("1500.00")})
        mail.outbox.clear()

        with django_capture_on_commit_callbacks(execute=True):
            responde(consulta, para_reponer["perez"], {"MAR001": Decimal("1400.00")})

        consulta.refresh_from_db()
        assert consulta.estado == "Finalizada"
        pedido = Pedido.objects.get()
        assert (pedido.es_automatico, pedido.usuario, pedido.proveedor, pedido.consulta) == (
            True,
            None,
            para_reponer["perez"],
            consulta,
        )
        assert [(i.cantidad, i.precio_total_compra) for i in pedido.items.all()] == [
            (50, Decimal("70000.00"))
        ]
        assert sorted((c.to[0], c.subject) for c in mail.outbox) == [
            ("gerente@gama.com", "Respuestas de la consulta CON-00000001"),
            ("ventas@perez.com.ar", "Pedido de mercancía PED-00000001"),
        ]
        assert LISTAS in [a["operacion"] for a in avisados]
        assert pedido_automatico(avisados) == [
            (
                "PED-00000001 a Distribuidora Pérez S.R.L.: Martillo carpintero (MAR001), "
                "50 unidades (consulta CON-00000001)",
                True,
            )
        ]

    def test_el_cierre_sin_ofertas_avisa(
        self, para_reponer, a_perez_y_lopez, avisados, django_capture_on_commit_callbacks
    ):
        """[CP-1952]"""
        from django.core import mail

        from apps.pedidos.models import Pedido

        consulta = a_perez_y_lopez()
        responde(consulta, para_reponer["lopez"], {"MAR001": None})
        mail.outbox.clear()

        with django_capture_on_commit_callbacks(execute=True):
            responde(consulta, para_reponer["perez"], {"MAR001": None})

        consulta.refresh_from_db()
        assert consulta.estado == "Finalizada"
        assert Pedido.objects.count() == 0
        assert [c.to for c in mail.outbox] == [["gerente@gama.com"]]
        assert reposiciones(avisados) == [
            (
                "La reposición automática de Martillo carpintero (MAR001) no se concretó: "
                "ningún proveedor lo tiene disponible. Realice otro pedido.",
                False,
            )
        ]
        assert pedido_automatico(avisados) == []

    def test_una_consulta_manual_no_pide_sola(
        self, para_reponer, a_perez_y_lopez, avisados, django_capture_on_commit_callbacks
    ):
        """[CP-1953]"""
        from apps.pedidos.models import Pedido

        consulta = a_perez_y_lopez(automatica=False)
        responde(consulta, para_reponer["lopez"], {"MAR001": Decimal("1500.00")})

        with django_capture_on_commit_callbacks(execute=True):
            responde(consulta, para_reponer["perez"], {"MAR001": Decimal("1400.00")})

        consulta.refresh_from_db()
        assert consulta.estado == "Respondida"
        assert Pedido.objects.count() == 0
        assert reposiciones(avisados) == []
        assert pedido_automatico(avisados) == []
