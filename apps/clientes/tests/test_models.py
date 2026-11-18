"""
Pruebas del modelo del módulo de Clientes — Gestión Gama.

Pruebas unitarias del modelo (paso 1 del plan, D-422): las reglas de cada dato,
el DNI único, el alta, la modificación, las reservas pendientes y la baja
lógica, el estado del cliente y las operaciones simultáneas.

Fuentes: CU-109, CU-110, CU-111, CO-123 a CO-127, los DSD de CO-123 a CO-127,
RNF-08, el modelo relacional y las decisiones del autor D-422 a D-433. El DNI
y el teléfono demasiado largos, con D-678.

Del código existente se toman solo los nombres de los atributos de Cliente, que
son los del modelo relacional (D-314). Las reservas y las ventas se crean
directamente en la base (D-433).
"""

import threading

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction

from apps.clientes.models import Cliente
from apps.ventas.models import Reserva

from .conftest import DATOS_VALIDOS, guardar_cliente, reservar

# Los atributos de Cliente, por dato del alta.
ATRIBUTO = {
    "nombre": "nombre_cliente",
    "apellido": "apellido_cliente",
    "dni": "dni_cliente",
    "correo": "correo_cliente",
    "telefono": "telefono_cliente",
}
OBLIGATORIO = {
    "nombre": "El nombre es obligatorio.",
    "apellido": "El apellido es obligatorio.",
    "dni": "El DNI es obligatorio.",
    "correo": "El correo es obligatorio.",
    "telefono": "El teléfono es obligatorio.",
}
LETRAS_NOMBRE = "El nombre solo puede tener letras y espacios."
LETRAS_APELLIDO = "El apellido solo puede tener letras y espacios."
FORMATO_DNI = "El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios."
FORMATO_TELEFONO = "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones."
FORMATO_CORREO = "El correo debe tener el formato nombre@dominio.extensión."
DADO_DE_BAJA = "El cliente ya está dado de baja."
NO_DADO_DE_BAJA = "El cliente no está dado de baja."

# Un correo con el formato correcto de 100 caracteres (los rótulos del dominio,
# de menos de 64): con una "b" más tiene 101.
CORREO_DE_100 = "juan.perez@" + "a" * 60 + "." + "b" * 24 + ".com"


# ---------------------------------------------------------------------------- ayudas


def crear(**cambios):
    """Da de alta un cliente con los datos válidos, cambiando los indicados."""
    return Cliente.crear(**dict(DATOS_VALIDOS, **cambios))


def errores_del_alta(**cambios):
    """Los errores, por atributo, del alta con esos cambios (que debe rechazarse)."""
    with pytest.raises(ValidationError) as rechazo:
        crear(**cambios)
    return rechazo.value.message_dict


def datos_de(cliente):
    cliente.refresh_from_db()
    return (
        cliente.nombre_cliente,
        cliente.apellido_cliente,
        cliente.dni_cliente,
        cliente.correo_cliente,
        cliente.telefono_cliente,
        cliente.baja,
    )


def modificar(cliente, **cambios):
    """Modifica el cliente con sus datos actuales, cambiando los indicados."""
    datos = {
        "nombre": cliente.nombre_cliente,
        "apellido": cliente.apellido_cliente,
        "correo": cliente.correo_cliente,
        "telefono": cliente.telefono_cliente,
    }
    datos.update(cambios)
    return cliente.modificar(**datos)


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
# 1. ALTA DE CLIENTE — CU-109, CO-123, D-423 a D-431
# ############################################################################


@pytest.mark.django_db
class TestAltaDeCliente:
    def test_alta_con_datos_validos(self):
        """[CP-825]"""
        cliente = crear()

        assert Cliente.objects.count() == 1
        assert datos_de(cliente) == (
            "Juan",
            "Pérez",
            "30123456",
            "juan.perez@gmail.com",
            "3874123456",
            False,
        )
        assert cliente == Cliente.objects.get()

    def test_se_quitan_los_espacios_de_los_extremos(self):
        """[CP-825] paso 2"""
        cliente = crear(
            nombre="  José María  ",
            apellido="  Núñez Agüero  ",
            dni=" 30123456 ",
            correo=" juan.perez@gmail.com ",
            telefono=" 3874123456 ",
        )

        assert datos_de(cliente)[:5] == (
            "José María",
            "Núñez Agüero",
            "30123456",
            "juan.perez@gmail.com",
            "3874123456",
        )

    @pytest.mark.parametrize("dato", ["nombre", "apellido", "dni", "correo", "telefono"])
    def test_dato_obligatorio(self, dato):
        """[CP-827] paso 1"""
        assert errores_del_alta(**{dato: ""}) == {ATRIBUTO[dato]: [OBLIGATORIO[dato]]}
        assert not Cliente.objects.exists()

    def test_nombre_con_solo_espacios(self):
        """[CP-827] paso 2"""
        assert errores_del_alta(nombre="   ") == {"nombre_cliente": [OBLIGATORIO["nombre"]]}
        assert not Cliente.objects.exists()

    def test_letras_admitidas_en_el_nombre_y_el_apellido(self):
        """[CP-828]"""
        nombres = [
            ("Ñandú", "Güemes", "30123456"),
            ("Ángela Inés", "Muñoz Ortúzar", "30123457"),
            ("ÚRSULA", "AGÜERO PEÑA", "30123458"),
            ("Güido", "Ñúñez", "30123459"),
        ]

        for nombre, apellido, dni in nombres:
            cliente = crear(nombre=nombre, apellido=apellido, dni=dni)
            assert datos_de(cliente)[:2] == (nombre, apellido)
        assert Cliente.objects.count() == 4

    @pytest.mark.parametrize("nombre", ["Juan1", "Juan-Pablo", "Juan.", "Jöhn", "Jùan"])
    def test_nombre_con_caracteres_no_admitidos(self, nombre):
        """[CP-829] paso 1"""
        assert errores_del_alta(nombre=nombre) == {"nombre_cliente": [LETRAS_NOMBRE]}
        assert not Cliente.objects.exists()

    @pytest.mark.parametrize("apellido", ["Pérez2", "O’Connor", "Pérez_López"])
    def test_apellido_con_caracteres_no_admitidos(self, apellido):
        """[CP-829] paso 2"""
        assert errores_del_alta(apellido=apellido) == {"apellido_cliente": [LETRAS_APELLIDO]}
        assert not Cliente.objects.exists()

    def test_largo_maximo_del_nombre_y_del_apellido(self):
        """[CP-830] pasos 1 y 2"""
        con_nombre_largo = crear(nombre="  " + "a" * 50 + "  ")
        con_apellido_largo = crear(apellido="b" * 50, dni="30123457")

        assert datos_de(con_nombre_largo)[0] == "a" * 50
        assert datos_de(con_apellido_largo)[1] == "b" * 50

    @pytest.mark.parametrize(
        "dato, mensaje",
        [
            ("nombre", "El nombre no puede superar los 50 caracteres."),
            ("apellido", "El apellido no puede superar los 50 caracteres."),
        ],
    )
    def test_nombre_o_apellido_de_mas_de_50(self, dato, mensaje):
        """[CP-830] paso 3"""
        assert errores_del_alta(**{dato: "a" * 51}) == {ATRIBUTO[dato]: [mensaje]}
        assert not Cliente.objects.exists()

    def test_dni_valido(self):
        """[CP-831] paso 1"""
        for dni in ["1234567", "12345678", "90123456"]:
            assert datos_de(crear(dni=dni))[2] == dni
        assert Cliente.objects.count() == 3

    @pytest.mark.parametrize(
        "dni",
        [
            "123456",
            "123456789",
            "30.123.456",
            "30 123 456",
            "3012345a",
            "٣٠١٢٣٤٥٦",
            "01234567",  # empieza con 0
            "0123456",
        ],
    )
    def test_dni_invalido(self, dni):
        """[CP-831] paso 2"""
        assert errores_del_alta(dni=dni) == {"dni_cliente": [FORMATO_DNI]}
        assert not Cliente.objects.exists()

    def test_telefono_valido(self):
        """[CP-832] paso 1"""
        for telefono, dni in [("3874123456", "30123456"), ("543874123456789", "30123457")]:
            assert datos_de(crear(telefono=telefono, dni=dni))[4] == telefono
        assert Cliente.objects.count() == 2

    @pytest.mark.parametrize(
        "telefono",
        [
            "387412345",
            "5438741234567890",
            "387-4123456",
            "387 4123456",
            "+543874123456",
            "٣٨٧٤١٢٣٤٥٦",
        ],
    )
    def test_telefono_invalido(self, telefono):
        """[CP-832] paso 2"""
        assert errores_del_alta(telefono=telefono) == {"telefono_cliente": [FORMATO_TELEFONO]}
        assert not Cliente.objects.exists()

    def test_correos_validos(self):
        """[CP-833]"""
        correos = [
            "juan.perez@gmail.com",
            "j+promos@mail.com.ar",
            "JUAN@GMAIL.COM",
            '"juan.perez"@gmail.com',
        ]

        for numero, correo in enumerate(correos):
            cliente = crear(correo=correo, dni=f"3012345{numero}")
            assert datos_de(cliente)[3] == correo
        assert Cliente.objects.count() == 4

    @pytest.mark.parametrize(
        "correo",
        [
            "juanperez.gmail.com",
            "juan@",
            "@gmail.com",
            "juan@gmail",
            "juan@localhost",
            "juan@[192.168.0.1]",
            "juan perez@gmail.com",
            "juan@gm\nail.com",
        ],
    )
    def test_correo_invalido(self, correo):
        """[CP-834] paso 1"""
        assert errores_del_alta(correo=correo) == {"correo_cliente": [FORMATO_CORREO]}
        assert not Cliente.objects.exists()

    def test_largo_maximo_del_correo(self):
        """[CP-834] paso 2"""
        assert len(CORREO_DE_100) == 100

        cliente = crear(correo=CORREO_DE_100)
        errores = errores_del_alta(correo=CORREO_DE_100 + "b", dni="30123457")

        assert datos_de(cliente)[3] == CORREO_DE_100
        assert errores == {"correo_cliente": ["El correo no puede superar los 100 caracteres."]}
        assert Cliente.objects.count() == 1

    def test_varios_errores_a_la_vez(self):
        """[CP-835]"""
        errores = errores_del_alta(nombre="Juan1", dni="123", correo="juan@")

        assert errores == {
            "nombre_cliente": [LETRAS_NOMBRE],
            "dni_cliente": [FORMATO_DNI],
            "correo_cliente": [FORMATO_CORREO],
        }
        assert not Cliente.objects.exists()

    @pytest.mark.parametrize(
        "dni, mensaje",
        [
            ("30123456", 'Ya existe un cliente con ese DNI: "Pérez, Juan".'),
            ("28111222", 'Ya existe un cliente con ese DNI: "Gómez, Ana" (dado de baja).'),
            (" 30123456 ", 'Ya existe un cliente con ese DNI: "Pérez, Juan".'),
        ],
    )
    def test_dni_repetido(self, perez, gomez, dni, mensaje):
        """[CP-836]"""
        assert errores_del_alta(dni=dni) == {"dni_cliente": [mensaje]}
        assert Cliente.objects.count() == 2

    def test_telefono_y_correo_repetidos(self, perez):
        """[CP-837]"""
        cliente = crear(
            nombre="María",
            apellido="López",
            dni="31555666",
            correo="juan.perez@gmail.com",
            telefono="3874123456",
        )

        assert datos_de(cliente)[3:5] == datos_de(perez)[3:5]
        assert Cliente.objects.count() == 2


@pytest.mark.django_db(transaction=True)
class TestAltasSimultaneas:
    def test_dos_altas_con_el_mismo_dni(self):
        """[CP-838]"""
        with transaction.atomic():
            crear()
            hilo, segunda = en_otra_conexion(
                lambda: crear(nombre="María", apellido="López", telefono="3815000111")
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].message_dict == {
            "dni_cliente": ['Ya existe un cliente con ese DNI: "Pérez, Juan".']
        }
        assert list(Cliente.objects.values_list("apellido_cliente", flat=True)) == ["Pérez"]


# ############################################################################
# 2. MODIFICACIÓN DE CLIENTE — CU-110, CO-125, D-423, D-429 a D-431
# ############################################################################


@pytest.mark.django_db
class TestModificacionDeCliente:
    def test_modificar_con_datos_validos(self, perez):
        """[CP-839]"""
        devuelto = perez.modificar(
            nombre="Juan Carlos",
            apellido="Pérez Gil",
            correo="jc.perez@hotmail.com",
            telefono="3875999888",
        )

        assert datos_de(perez) == (
            "Juan Carlos",
            "Pérez Gil",
            "30123456",
            "jc.perez@hotmail.com",
            "3875999888",
            False,
        )
        assert devuelto == perez

    def test_la_modificacion_quita_los_espacios_de_los_extremos(self, perez):
        """[CP-839] paso 2"""
        perez.modificar(
            nombre="  Juan Carlos  ",
            apellido=" Pérez ",
            correo=" jc.perez@hotmail.com ",
            telefono=" 3875999888 ",
        )

        assert datos_de(perez)[:5] == (
            "Juan Carlos",
            "Pérez",
            "30123456",
            "jc.perez@hotmail.com",
            "3875999888",
        )

    @pytest.mark.parametrize(
        "dato, valor, mensaje",
        [
            ("nombre", "", OBLIGATORIO["nombre"]),
            ("apellido", "Pérez2", LETRAS_APELLIDO),
            ("correo", "juan@localhost", FORMATO_CORREO),
            ("telefono", "387-412", FORMATO_TELEFONO),
            ("nombre", "a" * 51, "El nombre no puede superar los 50 caracteres."),
        ],
    )
    def test_modificar_con_datos_invalidos(self, perez, dato, valor, mensaje):
        """[CP-841]"""
        antes = datos_de(perez)

        with pytest.raises(ValidationError) as rechazo:
            modificar(perez, **{dato: valor})

        assert rechazo.value.message_dict == {ATRIBUTO[dato]: [mensaje]}
        # El cliente con el que se pidió la modificación, sin volver a leerlo.
        en_memoria = (
            perez.nombre_cliente,
            perez.apellido_cliente,
            perez.dni_cliente,
            perez.correo_cliente,
            perez.telefono_cliente,
            perez.baja,
        )
        assert en_memoria == antes
        assert datos_de(perez) == antes

    def test_modificar_a_un_telefono_o_un_correo_de_otro_cliente(self, perez, lopez):
        """[CP-837] paso 2"""
        modificar(lopez, correo="juan.perez@gmail.com", telefono="3874123456")

        assert datos_de(lopez)[3:5] == datos_de(perez)[3:5]

    def test_no_se_modifica_un_cliente_dado_de_baja(self, gomez):
        """[CP-843]"""
        antes = datos_de(gomez)

        with pytest.raises(ValidationError) as rechazo:
            modificar(gomez, nombre="Ana María")

        assert rechazo.value.messages == [DADO_DE_BAJA]
        assert datos_de(gomez) == antes


# ############################################################################
# 3. RESERVAS PENDIENTES Y BAJA DE CLIENTE — CU-111, CO-126, CO-127, D-429 a D-431
# ############################################################################


@pytest.mark.django_db
class TestBajaDeCliente:
    def test_reservas_pendientes_del_cliente(self, perez, lopez):
        """[CP-844]"""
        reservar(perez, 4, "Pendiente")
        reservar(perez, 2, "Anulada")
        reservar(perez, 3, "Confirmada")
        reservar(perez, 1, "Pendiente")
        reservar(lopez, 5, "Pendiente")
        diaz = guardar_cliente("Luis", "Díaz", "32777888", "luis.diaz@gmail.com", "3816222333")

        def codigos(cliente):
            return [reserva.cod_reserva for reserva in cliente.reservas_pendientes()]

        assert codigos(perez) == ["RVA-00000001", "RVA-00000004"]
        assert codigos(lopez) == ["RVA-00000005"]
        assert codigos(diaz) == []

    def test_dar_de_baja_un_cliente(self, perez, venta_de):
        """[CP-845]"""
        reservar(perez, 2, "Anulada")
        reservar(perez, 3, "Confirmada")
        venta = venta_de(perez)
        antes = datos_de(perez)

        perez.dar_baja()

        assert datos_de(perez) == antes[:5] + (True,)
        assert sorted(perez.reservas.values_list("cod_reserva", flat=True)) == [
            "RVA-00000002",
            "RVA-00000003",
        ]
        venta.refresh_from_db()
        assert venta.cliente == perez

    def test_la_baja_se_rechaza_con_reservas_pendientes(self, perez):
        """[CP-846]"""
        reservar(perez, 4, "Pendiente")
        reservar(perez, 2, "Anulada")
        reservar(perez, 1, "Pendiente")

        with pytest.raises(ValidationError) as rechazo:
            perez.dar_baja()

        assert rechazo.value.messages == [
            "El cliente tiene reservas pendientes: RVA-00000001, RVA-00000004."
        ]
        assert datos_de(perez)[5] is False
        assert Reserva.objects.filter(estado="Pendiente").count() == 2

    def test_dar_de_baja_un_cliente_ya_dado_de_baja(self, gomez):
        """[CP-847]"""
        antes = datos_de(gomez)

        with pytest.raises(ValidationError) as rechazo:
            gomez.dar_baja()

        assert rechazo.value.messages == [DADO_DE_BAJA]
        assert datos_de(gomez) == antes


@pytest.mark.django_db(transaction=True)
class TestOperacionesSimultaneas:
    @pytest.mark.parametrize(
        "segunda",
        [
            lambda cliente: cliente.dar_baja(),
            lambda cliente: modificar(cliente, nombre="Juan Carlos"),
        ],
        ids=["baja", "modificacion"],
    )
    def test_la_segunda_operacion_espera_y_ve_la_baja(self, perez, segunda):
        """[CP-848]"""
        with transaction.atomic():
            Cliente.objects.get(pk=perez.pk).dar_baja()
            hilo, salida = en_otra_conexion(lambda: segunda(Cliente.objects.get(pk=perez.pk)))
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [DADO_DE_BAJA]
        assert datos_de(perez)[0] == "Juan"
        assert datos_de(perez)[5] is True


# ############################################################################
# 4. INTEGRIDAD EN LA BASE — RNF-08, modelo relacional, D-423, D-428
# ############################################################################


@pytest.mark.django_db
class TestIntegridad:
    def test_el_dni_es_unico_en_la_base(self, perez):
        """[CP-849] paso 1"""
        with pytest.raises(IntegrityError), transaction.atomic():
            guardar_cliente("María", "López", "30123456", "maria.lopez@gmail.com", "3815000111")

    def test_el_telefono_no_es_unico_en_la_base(self, perez):
        """[CP-849] paso 2"""
        guardar_cliente("María", "López", "31555666", "maria.lopez@gmail.com", "3874123456")

        assert Cliente.objects.filter(telefono_cliente="3874123456").count() == 2


@pytest.mark.django_db
class TestDniYTelefonoDemasiadoLargos:
    @pytest.mark.parametrize(
        "dato, valor, atributo, mensaje",
        [
            ("dni", "1234567890123456", "dni_cliente", FORMATO_DNI),
            ("telefono", "387412345678901234567", "telefono_cliente", FORMATO_TELEFONO),
        ],
        ids=["dni-de-16", "telefono-de-21"],
    )
    def test_el_alta_informa_solo_el_formato(self, dato, valor, atributo, mensaje):
        """[CP-1279] Pasos 1 y 2."""
        assert errores_del_alta(**{dato: valor}) == {atributo: [mensaje]}
        assert not Cliente.objects.exists()

    def test_la_modificacion_informa_solo_el_formato(self, perez):
        """[CP-1279] Paso 3."""
        antes = datos_de(perez)

        with pytest.raises(ValidationError) as rechazo:
            modificar(perez, telefono="387412345678901234567")

        assert rechazo.value.message_dict == {"telefono_cliente": [FORMATO_TELEFONO]}
        assert datos_de(perez) == antes


# ############################################################################
# 14. REACTIVACIÓN — CU-127, CO-136, CO-137, D-744
# ############################################################################


@pytest.mark.django_db
class TestReactivacion:
    def test_reactivar_un_cliente(self, gomez, venta_de):
        """[CP-1337]"""
        reservar(gomez, 2, "Anulada")
        venta = venta_de(gomez)
        antes = datos_de(gomez)

        gomez.reactivar()

        assert datos_de(gomez) == antes[:5] + (False,)
        assert list(gomez.reservas.values_list("cod_reserva", flat=True)) == ["RVA-00000002"]
        venta.refresh_from_db()
        assert venta.cliente == gomez

    def test_reactivar_un_cliente_activo(self, perez):
        """[CP-1338]"""
        antes = datos_de(perez)

        with pytest.raises(ValidationError) as rechazo:
            perez.reactivar()

        assert rechazo.value.messages == [NO_DADO_DE_BAJA]
        assert datos_de(perez) == antes

    def test_la_reactivacion_relee_el_cliente(self, gomez):
        """[CP-1339]"""
        leido = Cliente.objects.get(pk=gomez.pk)
        Cliente.objects.get(pk=gomez.pk).reactivar()  # otro usuario, mientras tanto

        with pytest.raises(ValidationError) as rechazo:
            leido.reactivar()

        assert rechazo.value.messages == [NO_DADO_DE_BAJA]
        assert datos_de(gomez)[5] is False
