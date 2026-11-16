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
"""

import threading
from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from freezegun import freeze_time

from apps.proveedores.models import Proveedor, RespuestaProveedor

from .conftest import DATOS_VALIDOS, guardar_consulta, guardar_proveedor

# El punto de contacto con pedidos, donde lo usa el modelo (D-775).
PEDIDOS_PENDIENTES = "apps.proveedores.models.pedidos_pendientes_del_proveedor"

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


def pedidos_pendientes(*codigos):
    """Simula el punto de contacto con pedidos: el proveedor tiene esos pedidos pendientes."""
    return patch(PEDIDOS_PENDIENTES, return_value=list(codigos))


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

        with pedidos_pendientes() as consultado:
            perez.dar_baja()

        consultado.assert_called_once_with(perez)
        assert datos_de(perez) == antes[:4] + (True,)
        # Conserva su historial de consultas (CU-30 paso 5).
        consultas = RespuestaProveedor.objects.filter(proveedor=perez)
        assert list(consultas.values_list("consulta__cod_consulta", flat=True)) == ["CON-00000002"]

    def test_la_baja_se_rechaza_con_pedidos_pendientes(self, perez):
        """[CP-1405]"""
        with pedidos_pendientes("PED-00000007"), pytest.raises(ValidationError) as rechazo:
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

        with pedidos_pendientes(), pytest.raises(ValidationError) as rechazo:
            perez.dar_baja()

        assert rechazo.value.messages == [PENDIENTES.format("CON-00000003, CON-00000004")]
        assert datos_de(perez)[4] is False

    def test_la_baja_se_rechaza_con_pedidos_y_consultas_pendientes(self, perez):
        """[CP-1407]"""
        guardar_consulta(4, "Pendiente", [perez])

        with (
            pedidos_pendientes("PED-00000007", "PED-00000009"),
            pytest.raises(ValidationError) as rechazo,
        ):
            perez.dar_baja()

        assert rechazo.value.messages == [
            PENDIENTES.format("PED-00000007, PED-00000009, CON-00000004")
        ]
        assert datos_de(perez)[4] is False

    def test_dar_de_baja_un_proveedor_ya_dado_de_baja(self, gomez):
        """[CP-1408]"""
        antes = datos_de(gomez)

        with pedidos_pendientes(), pytest.raises(ValidationError) as rechazo:
            gomez.dar_baja()

        assert rechazo.value.messages == [DADO_DE_BAJA]
        assert datos_de(gomez) == antes


@pytest.mark.django_db(transaction=True)
class TestOperacionesSimultaneas:
    @pytest.mark.parametrize(
        "segunda",
        [
            lambda proveedor: proveedor.dar_baja(),
            lambda proveedor: modificar(proveedor, nombre="Pérez Mayorista"),
        ],
        ids=["baja", "modificacion"],
    )
    def test_la_segunda_operacion_espera_y_ve_la_baja(self, perez, segunda):
        """[CP-1409]"""
        with pedidos_pendientes():
            with transaction.atomic():
                Proveedor.objects.get(pk=perez.pk).dar_baja()
                hilo, salida = en_otra_conexion(lambda: segunda(Proveedor.objects.get(pk=perez.pk)))
                hilo.join(timeout=2)
                esperaba = hilo.is_alive()
            hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [DADO_DE_BAJA]
        assert datos_de(perez)[0] == "Distribuidora Pérez S.R.L."
        assert datos_de(perez)[4] is True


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
