"""
Pruebas del modelo del módulo de Usuarios — Gestión Gama.

Pruebas unitarias del modelo (paso 1 del plan, D-559): los datos y sus reglas,
el estado, el DNI y el correo únicos, la contraseña, los roles, las operaciones
(registrar, confirmar y rechazar el registro, modificar, modificar los roles y
dar de baja), las operaciones simultáneas, el gerente inicial y lo que impide la
base.

Fuentes: CU-42 a CU-44, CU-46, CU-47, CO-49 a CO-53, CO-56 a CO-58, CO-60,
RF-18, RF-20, RF-21, RNF-13, RNF-14, el modelo relacional y las decisiones del
autor D-559 a D-573. El registro sin confirmar (la tabla Registro), con D-680 a
D-684. La cuenta vinculada a Google, con D-690 a D-692.

Los nombres de los atributos son los del modelo relacional (D-560); los de las
operaciones, los de D-565 y D-566.
"""

import threading
from datetime import datetime, timedelta

import pytest
from celery.schedules import crontab
from django.contrib.auth.hashers import check_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.utils import timezone
from freezegun import freeze_time

from apps.roles.models import Rol
from apps.usuarios.models import Registro, Usuario
from apps.usuarios.tasks import vencer_registros

from .ayudantes import crear_usuario
from .conftest import DATOS_VALIDOS, rol_nuevo

# El dato del registro y el atributo del usuario que le corresponde.
ATRIBUTO = {
    "nombre": "nombre_usuario",
    "apellido": "apellido_usuario",
    "dni": "dni_usuario",
    "correo": "correo_usuario",
    "telefono": "telefono_usuario",
    "direccion": "direccion_usuario",
    "contrasena": "password",
}
OBLIGATORIO = {
    "nombre": "El nombre es obligatorio.",
    "apellido": "El apellido es obligatorio.",
    "dni": "El DNI es obligatorio.",
    "correo": "El correo es obligatorio.",
    "telefono": "El teléfono es obligatorio.",
    "direccion": "La dirección es obligatoria.",
    "contrasena": "La contraseña es obligatoria.",
}
LETRAS_NOMBRE = "El nombre solo puede tener letras y espacios."
LETRAS_APELLIDO = "El apellido solo puede tener letras y espacios."
FORMATO_DNI = "El DNI debe tener 7 u 8 dígitos, sin puntos ni espacios."
FORMATO_TELEFONO = "El teléfono debe tener entre 10 y 15 dígitos, sin espacios ni guiones."
FORMATO_CORREO = "El correo debe tener el formato nombre@dominio.extensión."
DNI_REPETIDO = "Ya existe una cuenta con ese DNI."
CORREO_REPETIDO = "Ya existe una cuenta con ese correo."
PENDIENTE_DNI = "Ya existe una cuenta pendiente de confirmación con ese DNI."
PENDIENTE_CORREO = "Ya existe una cuenta pendiente de confirmación con ese correo."
ENLACE_INVALIDO = "El enlace de confirmación no es válido o venció. Regístrese nuevamente."
LARGO = "La contraseña debe tener al menos 8 caracteres."
MAYUSCULA = "La contraseña debe tener al menos una letra mayúscula."
NUMERO = "La contraseña debe tener al menos un número."
ESPECIAL = "La contraseña debe tener al menos un carácter especial."
PARECIDA = "La contraseña se parece demasiado a los datos del usuario."
COMUN = "La contraseña es demasiado común."
SOLO_NUMEROS = "La contraseña no puede tener solo números."
NO_PENDIENTE = "El registro no está pendiente de confirmación."
NO_SE_MODIFICA = "No se puede modificar: el usuario no está activo."
NO_SE_DA_DE_BAJA = "No se puede dar de baja: el usuario no está activo."
ROLES_NO_ACTIVO = "No se pueden modificar los roles: el usuario no está activo."
NO_DADO_DE_BAJA = "El usuario no está dado de baja."
YA_VINCULADA = "Su cuenta ya está vinculada a una cuenta de Google."
DE_OTRA_CUENTA = "Esa cuenta de Google ya está vinculada a otra cuenta."
CORREO_DE_OTRA = "El correo de esa cuenta de Google pertenece a otra cuenta del sistema."

PENDIENTE, ACTIVO, INACTIVO = "Pendiente", "Activo", "Inactivo"


# ---------------------------------------------------------------------------- ayudas


def registrar(**cambios):
    """
    Registra una cuenta con los datos válidos, cambiando los indicados, como lo
    hace el sistema: guarda el registro y lo confirma con el código del enlace.
    """
    registro = Registro.registrar(**dict(DATOS_VALIDOS, **cambios))
    return Registro.confirmar(registro.codigo())


def errores_del_registro(**cambios):
    """Los errores, por atributo, del registro (que debe rechazarse)."""
    with pytest.raises(ValidationError) as rechazo:
        registrar(**cambios)
    return rechazo.value.message_dict


def datos_de(usuario):
    usuario.refresh_from_db()
    return (
        usuario.nombre_usuario,
        usuario.apellido_usuario,
        usuario.dni_usuario,
        usuario.correo_usuario,
        usuario.telefono_usuario,
        usuario.direccion_usuario,
        usuario.estado,
        usuario.baja,
        sorted(usuario.roles.values_list("nombre_rol", flat=True)),
    )


def cantidad():
    return Usuario.objects.count()


def otro_dato(numero):
    """Un DNI y un correo distintos de los de los datos válidos."""
    return {"dni": str(32000000 + numero), "correo": f"otro{numero}@gmail.com"}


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


def segunda_espera(primera, segunda):
    """
    Hace la primera operación sin terminar su transacción y la segunda en otra
    conexión. Devuelve si la segunda esperó y lo que dejó.
    """
    with transaction.atomic():
        primera()
        hilo, salida = en_otra_conexion(segunda)
        hilo.join(timeout=2)
        esperaba = hilo.is_alive()
    hilo.join(timeout=30)
    return esperaba, salida


def roles_iniciales():
    """Los roles Gerente y Empleado, en una base vaciada por otra prueba (D-572)."""
    gerente = Rol.objects.get_or_create(
        pk=1, defaults={"nombre_rol": "Gerente", "descripcion": "Acceso total al sistema."}
    )[0]
    empleado = Rol.objects.get_or_create(
        pk=2, defaults={"nombre_rol": "Empleado", "descripcion": "Gestión de la ferretería."}
    )[0]
    return gerente, empleado


# ############################################################################
# 1. REGISTRO — CU-47, CO-60, D-560 a D-566, D-570
# ############################################################################


@pytest.mark.django_db
class TestRegistro:
    def test_registro_con_datos_validos(self, empleado_rol):
        """[CP-1283] paso 6"""
        usuario = registrar()

        assert usuario == Usuario.objects.get()
        assert datos_de(usuario) == (
            "Juan",
            "Pérez",
            "30123456",
            "juan.perez@gmail.com",
            "3874123456",
            "Av. Belgrano 1250, Salta",
            PENDIENTE,
            False,
            ["Empleado"],
        )
        assert usuario.tema == "claro"
        assert usuario.password != "Ferre#2026"
        assert usuario.check_password("Ferre#2026") is True
        assert usuario.check_password("otra") is False

    def test_se_quitan_los_espacios_de_los_extremos(self, empleado_rol):
        """[CP-1084]"""
        usuario = registrar(**{dato: f"  {valor}  " for dato, valor in DATOS_VALIDOS.items()})

        assert datos_de(usuario)[:6] == (
            "Juan",
            "Pérez",
            "30123456",
            "juan.perez@gmail.com",
            "3874123456",
            "Av. Belgrano 1250, Salta",
        )
        assert usuario.check_password("  Ferre#2026  ") is True
        assert usuario.check_password("Ferre#2026") is False

    @pytest.mark.parametrize("dato", list(OBLIGATORIO))
    def test_datos_obligatorios(self, empleado_rol, dato):
        """[CP-1085] paso 1"""
        errores = errores_del_registro(**{dato: ""})

        assert errores == {ATRIBUTO[dato]: [OBLIGATORIO[dato]]}
        assert cantidad() == 0

    @pytest.mark.parametrize("dato", [d for d in OBLIGATORIO if d != "contrasena"])
    def test_datos_con_solo_espacios(self, empleado_rol, dato):
        """[CP-1085] paso 2"""
        errores = errores_del_registro(**{dato: "   "})

        assert errores == {ATRIBUTO[dato]: [OBLIGATORIO[dato]]}
        assert cantidad() == 0

    def test_letras_admitidas_en_el_nombre_y_el_apellido(self, empleado_rol):
        """[CP-1086]"""
        usuario = registrar(nombre="José María", apellido="Núñez Agüero")

        assert datos_de(usuario)[:2] == ("José María", "Núñez Agüero")

    @pytest.mark.parametrize(
        "cambio, esperado",
        [
            ({"nombre": "Juan2"}, {"nombre_usuario": [LETRAS_NOMBRE]}),
            ({"nombre": "Juan-Carlos"}, {"nombre_usuario": [LETRAS_NOMBRE]}),
            ({"apellido": "Pérez."}, {"apellido_usuario": [LETRAS_APELLIDO]}),
            ({"nombre": "Françoise"}, {"nombre_usuario": [LETRAS_NOMBRE]}),
            ({"apellido": "Øster"}, {"apellido_usuario": [LETRAS_APELLIDO]}),
        ],
        ids=["numero", "guion", "punto", "cedilla", "o-barrada"],
    )
    def test_caracteres_no_admitidos(self, empleado_rol, cambio, esperado):
        """[CP-1087]"""
        assert errores_del_registro(**cambio) == esperado
        assert cantidad() == 0

    def test_largos_maximos(self, empleado_rol):
        """[CP-1088]"""
        # Correos con el formato correcto (rótulos del dominio de menos de 64).
        correo_de_80 = "juan.perez@" + "a" * 60 + "." + "b" * 4 + ".com"
        correo_de_81 = "juan.perez@" + "a" * 60 + "." + "b" * 5 + ".com"
        usuario = registrar(
            nombre="a" * 50, apellido="b" * 50, correo=correo_de_80, direccion="c" * 100
        )
        assert datos_de(usuario)[:6:2] == ("a" * 50, "30123456", "3874123456")
        assert datos_de(usuario)[3] == correo_de_80

        errores = errores_del_registro(
            nombre="a" * 51,
            apellido="b" * 51,
            dni="31000001",
            correo=correo_de_81,
            direccion="c" * 101,
        )
        assert errores == {
            "nombre_usuario": ["El nombre no puede superar los 50 caracteres."],
            "apellido_usuario": ["El apellido no puede superar los 50 caracteres."],
            "correo_usuario": ["El correo no puede superar los 80 caracteres."],
            "direccion_usuario": ["La dirección no puede superar los 100 caracteres."],
        }
        assert cantidad() == 1

    def test_formato_del_dni(self, empleado_rol):
        """[CP-1089]"""
        registrar(dni="1234567")
        registrar(dni="30123457", correo="otro@gmail.com")
        assert cantidad() == 2

        for dni in (
            "123456",
            "123456789",
            "01234567",
            "30.123.456",
            "30 123 456",
            "3012345a",
            "٣٠١٢٣٤٥٦",
        ):
            assert errores_del_registro(dni=dni, correo="nuevo@gmail.com") == {
                "dni_usuario": [FORMATO_DNI]
            }, dni
        assert cantidad() == 2

    def test_formato_del_telefono(self, empleado_rol):
        """[CP-1090]"""
        registrar(telefono="3874123456")
        registrar(telefono="543874123456123", **otro_dato(1))
        assert cantidad() == 2

        for telefono in (
            "387412345",
            "5438741234561234",
            "387-4123456",
            "387 4123456",
            "+543874123456",
        ):
            assert errores_del_registro(telefono=telefono, **otro_dato(2)) == {
                "telefono_usuario": [FORMATO_TELEFONO]
            }, telefono
        assert cantidad() == 2

    def test_formato_del_correo(self, empleado_rol):
        """[CP-1091]"""
        registrar(correo="juan.perez@gmail.com")
        registrar(correo="j_perez+gama@correo.com.ar", dni="32000001")
        assert cantidad() == 2

        for correo in (
            "juanperez",
            "juan@",
            "juan@gmail",
            "juan@localhost",
            "juan@[192.168.0.1]",
            "juan perez@gmail.com",
        ):
            assert errores_del_registro(correo=correo, dni="32000002") == {
                "correo_usuario": [FORMATO_CORREO]
            }, correo
        assert cantidad() == 2

    @pytest.mark.parametrize(
        "contrasena, esperado",
        [
            ("Fe#2026", [LARGO]),
            ("ferre#2026", [MAYUSCULA]),
            ("Ferre#gama", [NUMERO]),
            ("Ferre2026", [ESPECIAL]),
            ("ab", [LARGO, MAYUSCULA, NUMERO, ESPECIAL]),
        ],
        ids=["corta", "sin-mayuscula", "sin-numero", "sin-especial", "ninguna"],
    )
    def test_reglas_de_la_contrasena(self, empleado_rol, contrasena, esperado):
        """[CP-1092] pasos 1 a 5"""
        errores = errores_del_registro(contrasena=contrasena)

        assert list(errores) == ["password"]
        assert sorted(errores["password"]) == sorted(esperado)
        assert cantidad() == 0

    def test_mayusculas_y_caracteres_especiales(self, empleado_rol):
        """[CP-1092] paso 6"""
        registrar(contrasena="Ñandú#2026")
        assert cantidad() == 1

        assert errores_del_registro(contrasena="Ferre 2026", **otro_dato(1)) == {
            "password": [ESPECIAL]
        }
        assert cantidad() == 1

    @pytest.mark.parametrize(
        "contrasena, esperado",
        [
            ("Password1!", [COMUN]),
            ("Juan.Perez@gmail.com1", [PARECIDA]),
            ("30123456", [SOLO_NUMEROS, MAYUSCULA, ESPECIAL, PARECIDA]),
        ],
        ids=["comun", "parecida", "solo-numeros"],
    )
    def test_controles_de_django(self, empleado_rol, contrasena, esperado):
        """[CP-1093]"""
        errores = errores_del_registro(contrasena=contrasena)

        assert list(errores) == ["password"]
        assert sorted(errores["password"]) == sorted(esperado)
        assert cantidad() == 0

    def test_varios_errores_a_la_vez(self, empleado_rol):
        """[CP-1094]"""
        errores = errores_del_registro(
            nombre="Juan2",
            apellido="",
            dni="123",
            correo="juan@",
            telefono="123",
            direccion="",
            contrasena="mostrador",
        )

        assert {atributo: sorted(mensajes) for atributo, mensajes in errores.items()} == {
            "nombre_usuario": [LETRAS_NOMBRE],
            "apellido_usuario": [OBLIGATORIO["apellido"]],
            "dni_usuario": [FORMATO_DNI],
            "correo_usuario": [FORMATO_CORREO],
            "telefono_usuario": [FORMATO_TELEFONO],
            "direccion_usuario": [OBLIGATORIO["direccion"]],
            "password": sorted([MAYUSCULA, NUMERO, ESPECIAL]),
        }
        assert cantidad() == 0

    def test_dni_y_correo_repetidos(self, perez, lopez, gomez):
        """[CP-1095]"""
        for numero, dni in enumerate(("30123456", "31555666", "28111222"), 1):
            assert errores_del_registro(dni=dni, correo=f"nuevo{numero}@gmail.com") == {
                "dni_usuario": [DNI_REPETIDO]
            }, dni
        for numero, correo in enumerate(
            ("juan.perez@gmail.com", "maria.lopez@gmail.com", "ana.gomez@gmail.com"), 1
        ):
            assert errores_del_registro(correo=correo, dni=str(33000000 + numero)) == {
                "correo_usuario": [CORREO_REPETIDO]
            }, correo
        assert cantidad() == 3

        usuario = registrar(correo="Juan.Perez@gmail.com", dni="33000009")
        assert datos_de(usuario)[3] == "Juan.Perez@gmail.com"

    def test_el_registro_asigna_el_rol_empleado_por_su_id(self, empleado_rol):
        """[CP-1097]"""
        empleado_rol.modificar(
            "Vendedor", empleado_rol.descripcion, list(empleado_rol.permisos.all())
        )
        rol_nuevo("Empleado", "ventas.ver_ventas")

        usuario = registrar()

        assert list(usuario.roles.values_list("pk", flat=True)) == [2]
        assert datos_de(usuario)[8] == ["Vendedor"]


@pytest.mark.django_db(transaction=True)
class TestRegistrosSimultaneos:
    @pytest.mark.parametrize(
        "cambio, atributo, mensaje",
        [
            ({"correo": "otro@gmail.com"}, "dni_usuario", PENDIENTE_DNI),
            ({"dni": "32000000"}, "correo_usuario", PENDIENTE_CORREO),
        ],
        ids=["dni", "correo"],
    )
    def test_dos_registros_con_el_mismo_dato(self, cambio, atributo, mensaje):
        """[CP-1096]"""
        roles_iniciales()

        esperaba, segunda = segunda_espera(
            lambda: Registro.registrar(**DATOS_VALIDOS),
            lambda: Registro.registrar(**dict(DATOS_VALIDOS, **cambio)),
        )

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].message_dict == {atributo: [mensaje]}
        assert Registro.objects.filter(estado="Sin confirmar").count() == 1
        assert cantidad() == 0


# ############################################################################
# 2. CONFIRMAR O RECHAZAR UN REGISTRO — CU-42, CO-48, CO-49, D-566, D-567
# ############################################################################


@pytest.mark.django_db
class TestConfirmarORechazar:
    def test_confirmar_un_registro(self, lopez):
        """[CP-1098]"""
        antes = datos_de(lopez)

        lopez.confirmar_registro()

        assert datos_de(lopez) == antes[:6] + (ACTIVO, False, ["Empleado"])

    @pytest.mark.parametrize("operacion", ["confirmar_registro", "rechazar_registro"])
    def test_solo_un_registro_pendiente(self, perez, gomez, operacion):
        """[CP-1099]"""
        for usuario in (perez, gomez):
            antes = datos_de(usuario)
            with pytest.raises(ValidationError) as rechazo:
                getattr(usuario, operacion)()
            assert rechazo.value.messages == [NO_PENDIENTE]
            assert datos_de(Usuario.objects.get(pk=usuario.pk)) == antes

    def test_rechazar_un_registro(self, lopez):
        """[CP-1100]"""
        roles_antes = list(Rol.objects.values_list("pk", "nombre_rol", "baja"))

        lopez.rechazar_registro()

        assert not Usuario.objects.filter(dni_usuario="31555666").exists()
        assert list(Rol.objects.values_list("pk", "nombre_rol", "baja")) == roles_antes
        nueva = registrar(dni="31555666", correo="maria.lopez@gmail.com")
        assert datos_de(nueva)[6] == PENDIENTE


@pytest.mark.django_db(transaction=True)
class TestConfirmarYRechazarALaVez:
    def test_confirmar_y_rechazar_al_mismo_tiempo(self):
        """[CP-1102]"""
        _, empleado = roles_iniciales()
        lopez = crear_usuario(roles=[empleado], estado=PENDIENTE)

        esperaba, segunda = segunda_espera(
            lambda: Usuario.objects.get(pk=lopez.pk).confirmar_registro(),
            lambda: Usuario.objects.get(pk=lopez.pk).rechazar_registro(),
        )

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].messages == [NO_PENDIENTE]
        assert Usuario.objects.get(pk=lopez.pk).estado == ACTIVO

    @pytest.mark.parametrize("segunda", ["confirmar_registro", "rechazar_registro"])
    def test_el_rechazo_y_otra_operacion_al_mismo_tiempo(self, segunda):
        """[CP-1102] pasos 2 y 3"""
        _, empleado = roles_iniciales()
        lopez = crear_usuario(roles=[empleado], estado=PENDIENTE)

        esperaba, salida = segunda_espera(
            lambda: Usuario.objects.get(pk=lopez.pk).rechazar_registro(),
            lambda: getattr(Usuario.objects.get(pk=lopez.pk), segunda)(),
        )

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == ["La solicitud de registro ya no existe."]
        assert not Usuario.objects.filter(pk=lopez.pk).exists()


# ############################################################################
# 3. MODIFICACIÓN — CU-43, CO-50, CO-51, D-562, D-566
# ############################################################################


@pytest.mark.django_db
class TestModificacion:
    def test_modificar_con_datos_validos(self, perez):
        """[CP-1103]"""
        contrasena = perez.password

        devuelto = perez.modificar(
            nombre=" Juan Carlos ",
            apellido=" Pérez Gil ",
            telefono=" 3875999888 ",
            direccion=" Mitre 45, Salta ",
        )

        assert devuelto == perez
        assert datos_de(perez) == (
            "Juan Carlos",
            "Pérez Gil",
            "30123456",
            "juan.perez@gmail.com",
            "3875999888",
            "Mitre 45, Salta",
            ACTIVO,
            False,
            ["Empleado"],
        )
        assert perez.password == contrasena

    def test_modificar_con_datos_invalidos(self, perez):
        """[CP-1104]"""
        antes = datos_de(perez)

        with pytest.raises(ValidationError) as rechazo:
            perez.modificar(nombre="Juan2", apellido="", telefono="123", direccion="d" * 101)

        assert rechazo.value.message_dict == {
            "nombre_usuario": [LETRAS_NOMBRE],
            "apellido_usuario": [OBLIGATORIO["apellido"]],
            "telefono_usuario": [FORMATO_TELEFONO],
            "direccion_usuario": ["La dirección no puede superar los 100 caracteres."],
        }
        assert datos_de(Usuario.objects.get(pk=perez.pk)) == antes

    def test_solo_se_modifica_un_usuario_activo(self, lopez, gomez):
        """[CP-1105]"""
        for usuario in (lopez, gomez):
            antes = datos_de(usuario)
            with pytest.raises(ValidationError) as rechazo:
                usuario.modificar(
                    nombre="Otro", apellido="Nombre", telefono="3875999888", direccion="Mitre 45"
                )
            assert rechazo.value.messages == [NO_SE_MODIFICA]
            assert datos_de(Usuario.objects.get(pk=usuario.pk)) == antes

    def test_el_dni_y_el_telefono_demasiado_largos(self, perez):
        """[CP-1276]"""
        largos = {"dni": "1" * 16, "telefono": "1" * 21}
        with pytest.raises(ValidationError) as rechazo:
            Usuario.validar_registro(**dict(DATOS_VALIDOS, **largos))
        errores = rechazo.value.message_dict
        assert errores["dni_usuario"] == [FORMATO_DNI]
        assert errores["telefono_usuario"] == [FORMATO_TELEFONO]

        cantidad = Usuario.objects.count()
        errores = errores_del_registro(**largos)
        assert errores["dni_usuario"] == [FORMATO_DNI]
        assert errores["telefono_usuario"] == [FORMATO_TELEFONO]
        assert Usuario.objects.count() == cantidad

        antes = datos_de(perez)
        with pytest.raises(ValidationError) as rechazo:
            perez.modificar(
                nombre="Juan", apellido="Pérez", telefono="1" * 21, direccion="Mitre 45"
            )
        assert rechazo.value.message_dict == {"telefono_usuario": [FORMATO_TELEFONO]}
        assert datos_de(Usuario.objects.get(pk=perez.pk)) == antes


# ############################################################################
# 4. ROLES DEL USUARIO — CU-46, CO-56 a CO-58, D-565, D-569
# ############################################################################


@pytest.mark.django_db
class TestRolesDelUsuario:
    def test_modificar_los_roles(self, perez, empleado_rol, cajero_rol):
        """[CP-1106]"""
        perez.modificar_roles([empleado_rol, cajero_rol])
        assert datos_de(perez)[8] == ["Cajero", "Empleado"]

        perez.modificar_roles([cajero_rol])
        assert datos_de(perez)[8] == ["Cajero"]

    def test_un_usuario_puede_quedar_sin_roles(self, perez):
        """[CP-1107]"""
        perez.modificar_roles([])

        assert datos_de(perez)[6:] == (ACTIVO, False, [])

    def test_roles_que_no_se_pueden_asignar(self, perez, empleado_rol, gerente_rol, repositor_rol):
        """[CP-1108]"""
        for roles, mensaje in (
            ([empleado_rol, gerente_rol], "El rol de gerente no se puede asignar."),
            (
                [empleado_rol, repositor_rol],
                "No se puede asignar el rol Repositor: está dado de baja.",
            ),
        ):
            with pytest.raises(ValidationError) as rechazo:
                perez.modificar_roles(roles)
            assert rechazo.value.messages == [mensaje]
            assert datos_de(Usuario.objects.get(pk=perez.pk))[8] == ["Empleado"]

    def test_los_roles_del_usuario_gerente_no_se_modifican(self, gerente, gerente_rol, cajero_rol):
        """[CP-1109]"""
        for roles in ([cajero_rol], [gerente_rol, cajero_rol]):
            with pytest.raises(ValidationError) as rechazo:
                gerente.modificar_roles(roles)
            assert rechazo.value.messages == [
                "Los roles del usuario gerente no se pueden modificar."
            ]
            assert datos_de(Usuario.objects.get(pk=gerente.pk))[8] == ["Gerente"]

    def test_solo_se_modifican_los_roles_de_un_usuario_activo(self, lopez, gomez, cajero_rol):
        """[CP-1110]"""
        for usuario in (lopez, gomez):
            with pytest.raises(ValidationError) as rechazo:
                usuario.modificar_roles([cajero_rol])
            assert rechazo.value.messages == [ROLES_NO_ACTIVO]
            assert datos_de(Usuario.objects.get(pk=usuario.pk))[8] == ["Empleado"]


# ############################################################################
# 5. BAJA — CU-44, CO-52, CO-53, D-561, D-566, D-567
# ############################################################################


@pytest.mark.django_db
class TestBaja:
    def test_dar_de_baja_un_usuario(self, perez):
        """[CP-1112]"""
        contrasena = perez.password

        perez.dar_baja()

        assert datos_de(perez) == (
            "Juan",
            "Pérez",
            "30123456",
            "juan.perez@gmail.com",
            "3874123456",
            "Av. Belgrano 1250, Salta",
            INACTIVO,
            True,
            ["Empleado"],
        )
        assert perez.password == contrasena

    def test_el_usuario_gerente_no_se_da_de_baja(self, gerente):
        """[CP-1113]"""
        with pytest.raises(ValidationError) as rechazo:
            gerente.dar_baja()

        assert rechazo.value.messages == ["El usuario gerente no se puede dar de baja."]
        assert datos_de(Usuario.objects.get(pk=gerente.pk))[6:8] == (ACTIVO, False)

    def test_solo_se_da_de_baja_un_usuario_activo(self, lopez, gomez):
        """[CP-1114]"""
        for usuario in (lopez, gomez):
            antes = datos_de(usuario)
            with pytest.raises(ValidationError) as rechazo:
                usuario.dar_baja()
            assert rechazo.value.messages == [NO_SE_DA_DE_BAJA]
            assert datos_de(Usuario.objects.get(pk=usuario.pk)) == antes


@pytest.mark.django_db(transaction=True)
class TestOperacionesSimultaneas:
    @pytest.mark.parametrize(
        "segunda, mensaje",
        [
            (lambda usuario: usuario.dar_baja(), NO_SE_DA_DE_BAJA),
            (
                lambda usuario: usuario.modificar(
                    nombre="Juan Carlos",
                    apellido="Pérez",
                    telefono="3874123456",
                    direccion="Av. Belgrano 1250, Salta",
                ),
                NO_SE_MODIFICA,
            ),
            (lambda usuario: usuario.modificar_roles([]), ROLES_NO_ACTIVO),
        ],
        ids=["baja", "modificacion", "roles"],
    )
    def test_la_segunda_operacion_espera_y_ve_la_baja(self, segunda, mensaje):
        """[CP-1115]"""
        _, empleado = roles_iniciales()
        perez = crear_usuario(roles=[empleado], nombre_usuario="Juan", apellido_usuario="Pérez")

        esperaba, salida = segunda_espera(
            lambda: Usuario.objects.get(pk=perez.pk).dar_baja(),
            lambda: segunda(Usuario.objects.get(pk=perez.pk)),
        )

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [mensaje]
        assert datos_de(perez)[0] == "Juan"
        assert datos_de(perez)[6:] == (INACTIVO, True, ["Empleado"])


# ############################################################################
# 6. EL GERENTE INICIAL — RF-20, RF-21, D-568
# ############################################################################

DATOS_GERENTE = {
    "correo_usuario": "martin.gomez@gmail.com",
    "password": "Gerente#2026",
    "nombre_usuario": "Martín",
    "apellido_usuario": "Gómez",
    "dni_usuario": "25333444",
    "telefono_usuario": "3874000111",
    "direccion_usuario": "España 300, Salta",
}


@pytest.mark.django_db
class TestGerenteInicial:
    def test_crear_el_gerente_inicial(self, gerente_rol):
        """[CP-1116]"""
        gerente = Usuario.objects.create_superuser(**DATOS_GERENTE)

        assert datos_de(gerente) == (
            "Martín",
            "Gómez",
            "25333444",
            "martin.gomez@gmail.com",
            "3874000111",
            "España 300, Salta",
            ACTIVO,
            False,
            ["Gerente"],
        )
        assert (gerente.is_staff, gerente.is_superuser) == (True, True)
        assert gerente.check_password("Gerente#2026") is True

    def test_hay_un_solo_usuario_gerente(self, gerente):
        """[CP-1117]"""
        otro = dict(
            DATOS_GERENTE,
            correo_usuario="otro.gerente@gmail.com",
            dni_usuario="25333445",
        )

        with pytest.raises(ValidationError) as rechazo:
            Usuario.objects.create_superuser(**otro)

        assert rechazo.value.messages == ["Ya existe el usuario gerente."]
        assert not Usuario.objects.filter(dni_usuario="25333445").exists()


# ############################################################################
# 7. INTEGRIDAD EN LA BASE — modelo relacional, D-560, D-561, D-563
# ############################################################################


def guardar_sin_validar(**cambios):
    """Guarda directamente en la base un usuario activo con datos completos."""
    valores = {
        "nombre_usuario": "Laura",
        "apellido_usuario": "Ruiz",
        "dni_usuario": "34000000",
        "correo_usuario": "laura.ruiz@gmail.com",
        "telefono_usuario": "3874555666",
        "direccion_usuario": "Caseros 10, Salta",
        "password": "cifrada",
        "estado": ACTIVO,
        "baja": False,
    }
    valores.update(cambios)
    with transaction.atomic():
        Usuario.objects.bulk_create([Usuario(**valores)])


@pytest.mark.django_db
class TestIntegridad:
    @pytest.mark.parametrize(
        "cambio",
        [{"dni_usuario": "30123456"}, {"correo_usuario": "juan.perez@gmail.com"}],
        ids=["dni", "correo"],
    )
    def test_dni_y_correo_unicos_en_la_base(self, perez, cambio):
        """[CP-1118] pasos 1 y 2"""
        with pytest.raises(IntegrityError):
            guardar_sin_validar(**cambio)

    def test_el_correo_distingue_mayusculas_en_la_base(self, perez):
        """[CP-1118] paso 3"""
        guardar_sin_validar(correo_usuario="Juan.Perez@gmail.com")

        assert cantidad() == 2

    @pytest.mark.parametrize(
        "cambio",
        [{"baja": True, "estado": ACTIVO}, {"baja": False, "estado": INACTIVO}],
        ids=["baja-activo", "inactivo-sin-baja"],
    )
    def test_estado_y_baja_coherentes_en_la_base(self, db, cambio):
        """[CP-1119]"""
        with pytest.raises(IntegrityError):
            guardar_sin_validar(**cambio)

    @pytest.mark.parametrize(
        "atributo",
        [
            "nombre_usuario",
            "apellido_usuario",
            "dni_usuario",
            "correo_usuario",
            "telefono_usuario",
            "direccion_usuario",
            "password",
        ],
    )
    def test_datos_obligatorios_en_la_base(self, db, atributo):
        """[CP-1120]"""
        with pytest.raises(IntegrityError):
            guardar_sin_validar(**{atributo: None})


# ############################################################################
# 10. EL REGISTRO SIN CONFIRMAR — D-680 a D-684
# ############################################################################

# El 12/11/2026 a las 10:00, en la hora del sistema.
A_LAS_10 = timezone.make_aware(datetime(2026, 11, 12, 10, 0))


def rechazado(codigo):
    """Confirma con ese código, que debe rechazarse con el mensaje del enlace."""
    with pytest.raises(ValidationError) as rechazo:
        Registro.confirmar(codigo)
    assert rechazo.value.messages == [ENLACE_INVALIDO]


def guardar_registro(dni, correo, estado):
    """Guarda un registro directamente en la base, sin pasar por los controles."""
    Registro(
        nombre_registro="Juan",
        apellido_registro="Pérez",
        dni_registro=dni,
        correo_registro=correo,
        telefono_registro="3874123456",
        direccion_registro="Av. Belgrano 1250, Salta",
        contrasena_registro="cifrada",
        fecha_hora_registro=timezone.now(),
        estado=estado,
    ).save()


@pytest.mark.django_db
class TestRegistroSinConfirmar:
    def test_registrar_guarda_un_registro_sin_confirmar(self, empleado_rol):
        """[CP-1281]"""
        with freeze_time(A_LAS_10):
            registro = Registro.registrar(
                **dict(DATOS_VALIDOS, nombre="  Juan  ", direccion="  Av. Belgrano 1250, Salta  ")
            )

        registro.refresh_from_db()
        assert (
            registro.nombre_registro,
            registro.apellido_registro,
            registro.dni_registro,
            registro.correo_registro,
            registro.telefono_registro,
            registro.direccion_registro,
            registro.estado,
        ) == (
            "Juan",
            "Pérez",
            "30123456",
            "juan.perez@gmail.com",
            "3874123456",
            "Av. Belgrano 1250, Salta",
            "Sin confirmar",
        )
        assert registro.fecha_hora_registro == A_LAS_10
        assert registro.contrasena_registro != "Ferre#2026"
        assert check_password("Ferre#2026", registro.contrasena_registro)
        assert cantidad() == 0

    def test_los_controles_en_orden(self, empleado_rol):
        """[CP-1282]"""
        crear_usuario(
            dni_usuario="28111222", correo_usuario="ana@gama.com", estado="Inactivo", baja=True
        )

        with freeze_time(A_LAS_10):
            errores = errores_del_registro(dni="30.123.456", contrasena="corta")
            assert set(errores) == {"dni_usuario", "password"}
            assert errores["dni_usuario"] == [FORMATO_DNI]
            assert Registro.objects.count() == 0

            primero = Registro.registrar(**DATOS_VALIDOS)
            assert errores_del_registro(correo="otro@gmail.com") == {"dni_usuario": [PENDIENTE_DNI]}
            assert errores_del_registro(dni="31000111") == {"correo_usuario": [PENDIENTE_CORREO]}
            assert errores_del_registro(dni="28111222") == {
                "dni_usuario": [DNI_REPETIDO],
                "correo_usuario": [PENDIENTE_CORREO],
            }
            assert Registro.objects.count() == 1

        with freeze_time(A_LAS_10 + timedelta(minutes=61)):
            nuevo = Registro.registrar(**DATOS_VALIDOS)

        primero.refresh_from_db()
        assert primero.estado == "Vencido"
        assert nuevo.estado == "Sin confirmar"
        # Ninguna cuenta nueva: solo la de Ana, dada de baja.
        assert cantidad() == 1

        # Una cuenta y un registro sin confirmar con el mismo DNI: va primero la cuenta.
        crear_usuario(dni_usuario="30123456", correo_usuario="otra@gama.com")
        with freeze_time(A_LAS_10 + timedelta(minutes=62)):
            assert errores_del_registro(correo="tercero@gmail.com") == {
                "dni_usuario": [DNI_REPETIDO]
            }

    def test_confirmar_el_registro(self, empleado_rol):
        """[CP-1283]"""
        with freeze_time(A_LAS_10):
            juan = Registro.registrar(**DATOS_VALIDOS)
            maria = Registro.registrar(
                **dict(DATOS_VALIDOS, nombre="María", apellido="López", **otro_dato(1))
            )
            carlos = Registro.registrar(
                **dict(DATOS_VALIDOS, nombre="Carlos", apellido="Benítez", **otro_dato(2))
            )

        with freeze_time(A_LAS_10 + timedelta(minutes=59)):
            usuario = Registro.confirmar(juan.codigo())
            assert datos_de(usuario) == (
                "Juan",
                "Pérez",
                "30123456",
                "juan.perez@gmail.com",
                "3874123456",
                "Av. Belgrano 1250, Salta",
                PENDIENTE,
                False,
                ["Empleado"],
            )
            assert usuario.check_password("Ferre#2026")
            juan.refresh_from_db()
            assert juan.estado == "Confirmado"

            rechazado(juan.codigo())
            juan.refresh_from_db()
            assert juan.estado == "Confirmado"

        with freeze_time(A_LAS_10 + timedelta(minutes=61)):
            rechazado(maria.codigo())
        maria.refresh_from_db()
        assert maria.estado == "Vencido"

        with freeze_time(A_LAS_10 + timedelta(minutes=30)):
            codigo = carlos.codigo()
            rechazado(("B" if codigo[0] == "A" else "A") + codigo[1:])
            rechazado("cualquier-cosa")
            Registro.objects.filter(pk=carlos.pk).update(estado="Vencido")
            rechazado(codigo)

        assert cantidad() == 1

    def test_el_vencimiento_de_los_registros(self, empleado_rol, settings):
        """[CP-1284]"""
        with freeze_time(A_LAS_10 - timedelta(minutes=30)):
            reciente = Registro.registrar(**dict(DATOS_VALIDOS, **otro_dato(3)))
        with freeze_time(A_LAS_10 - timedelta(minutes=61)):
            viejo = Registro.registrar(**dict(DATOS_VALIDOS, **otro_dato(4)))
        with freeze_time(A_LAS_10 - timedelta(hours=2)):
            confirmado = Registro.registrar(**dict(DATOS_VALIDOS, **otro_dato(5)))
            Registro.confirmar(confirmado.codigo())
        with freeze_time(A_LAS_10 - timedelta(hours=3)):
            vencido = Registro.registrar(**dict(DATOS_VALIDOS, **otro_dato(6)))
        Registro.objects.filter(pk=vencido.pk).update(estado="Vencido")

        with freeze_time(A_LAS_10):
            vencer_registros()

        estados = {}
        for nombre, registro in (
            ("reciente", reciente),
            ("viejo", viejo),
            ("confirmado", confirmado),
            ("vencido", vencido),
        ):
            registro.refresh_from_db()
            estados[nombre] = registro.estado
        assert estados == {
            "reciente": "Sin confirmar",
            "viejo": "Vencido",
            "confirmado": "Confirmado",
            "vencido": "Vencido",
        }

        programadas = [
            tarea
            for tarea in settings.CELERY_BEAT_SCHEDULE.values()
            if tarea["task"] == "apps.usuarios.tasks.vencer_registros"
        ]
        assert len(programadas) == 1
        assert programadas[0]["schedule"] == crontab(minute="*/5")


@pytest.mark.django_db
class TestRegistroEnLaBase:
    @pytest.mark.parametrize(
        "primero, segundo",
        [
            (("30123456", "a@gama.com"), ("30123456", "b@gama.com")),
            (("30123456", "a@gama.com"), ("31000111", "a@gama.com")),
        ],
        ids=["dni", "correo"],
    )
    def test_un_solo_registro_sin_confirmar(self, primero, segundo):
        """[CP-1285] Pasos 1 y 2."""
        guardar_registro(*primero, "Sin confirmar")

        with pytest.raises(IntegrityError), transaction.atomic():
            guardar_registro(*segundo, "Sin confirmar")

    def test_repetidos_confirmados_y_vencidos(self):
        """[CP-1285] Paso 3."""
        for estado in ("Vencido", "Confirmado", "Sin confirmar"):
            guardar_registro("30123456", "juan@gama.com", estado)

        assert Registro.objects.count() == 3


# ############################################################################
# 11. LA CUENTA VINCULADA A GOOGLE — D-690 a D-692
# ############################################################################

YA_GOOGLE = "Esa cuenta de Google ya está registrada. Inicie sesión con Google."
YA_CORREO = (
    "Ya existe una cuenta con ese correo. Inicie sesión con su contraseña y vincule Google "
    "desde Mi cuenta."
)
DATOS_GOOGLE = {
    "id_google": "google-123",
    "nombre": "Juan",
    "apellido": "Pérez",
    "correo": "juan.perez@gmail.com",
    "dni": "30123456",
    "telefono": "3874123456",
    "direccion": "Av. Belgrano 1250, Salta",
}


def registrar_con_google(**cambios):
    """Registra con Google con los datos de Juan Pérez, cambiando los indicados."""
    return Usuario.registrar_con_google(**dict(DATOS_GOOGLE, **cambios))


def errores_con_google(**cambios):
    """Los errores, por atributo, del registro con Google (que debe rechazarse)."""
    with pytest.raises(ValidationError) as rechazo:
        registrar_con_google(**cambios)
    return rechazo.value.message_dict


@pytest.mark.django_db
class TestCuentaVinculadaAGoogle:
    def test_registrar_con_google(self, empleado_rol):
        """[CP-1291]"""
        usuario = registrar_con_google(nombre="  Juan  ", direccion="  Av. Belgrano 1250, Salta  ")

        assert datos_de(usuario) == (
            "Juan",
            "Pérez",
            "30123456",
            "juan.perez@gmail.com",
            "3874123456",
            "Av. Belgrano 1250, Salta",
            PENDIENTE,
            False,
            ["Empleado"],
        )
        assert usuario.id_google_usuario == "google-123"
        assert not usuario.has_usable_password()
        assert not usuario.check_password("Ferre#2026")
        assert not Registro.objects.exists()

    def test_las_reglas_de_los_datos(self, empleado_rol):
        """[CP-1292] Paso 1."""
        errores = errores_con_google(dni="30.123.456", telefono="123")

        assert errores == {"dni_usuario": [FORMATO_DNI], "telefono_usuario": [FORMATO_TELEFONO]}
        assert cantidad() == 0

    def test_el_correo_de_una_cuenta_existente(self, empleado_rol):
        """[CP-1292] Paso 2."""
        crear_usuario(correo_usuario="juan.perez@gmail.com")

        assert errores_con_google() == {"correo_usuario": [YA_CORREO]}
        assert cantidad() == 1

    def test_el_dni_de_una_cuenta_existente(self, empleado_rol):
        """[CP-1292] Paso 3."""
        crear_usuario(dni_usuario="30123456", correo_usuario="otra@gama.com")

        assert errores_con_google() == {"dni_usuario": [DNI_REPETIDO]}
        assert cantidad() == 1

    def test_un_registro_sin_confirmar_con_el_mismo_dni(self, empleado_rol):
        """[CP-1292] Paso 4."""
        Registro.registrar(**dict(DATOS_VALIDOS, correo="otro@gmail.com"))

        assert errores_con_google() == {"dni_usuario": [PENDIENTE_DNI]}
        assert cantidad() == 0

    def test_un_registro_sin_confirmar_con_el_mismo_correo(self, empleado_rol):
        """[CP-1292] Paso 5."""
        registro = Registro.registrar(**dict(DATOS_VALIDOS, dni="31000111"))

        usuario = registrar_con_google()

        assert usuario.estado == PENDIENTE
        registro.refresh_from_db()
        assert registro.estado == "Vencido"

    def test_la_cuenta_de_google_ya_registrada(self, empleado_rol):
        """[CP-1292] Paso 6."""
        registrar_con_google()

        with pytest.raises(ValidationError) as rechazo:
            registrar_con_google(correo="otro@gmail.com", dni="31000111")

        assert rechazo.value.messages == [YA_GOOGLE]

        # Con la cuenta de Google ya registrada y otro dato que falla: solo ese mensaje.
        with pytest.raises(ValidationError) as rechazo:
            registrar_con_google(correo="otro@gmail.com")
        assert rechazo.value.messages == [YA_GOOGLE]
        assert cantidad() == 1

    def test_la_base_no_repite_la_cuenta_de_google(self):
        """[CP-1293]"""
        crear_usuario(id_google_usuario="google-123")
        with pytest.raises(IntegrityError), transaction.atomic():
            crear_usuario(id_google_usuario="google-123")

        crear_usuario()
        crear_usuario()
        assert Usuario.objects.filter(id_google_usuario__isnull=True).count() == 2


# ############################################################################
# 12. REACTIVACIÓN — CU-128, CO-138, CO-139, D-749
# ############################################################################


@pytest.mark.django_db
class TestReactivacion:
    def test_reactivar_un_usuario(self, gomez, cajero_rol):
        """[CP-1348]"""
        gomez.roles.add(cajero_rol)
        antes = datos_de(gomez)
        contrasena = gomez.password

        gomez.reactivar()

        assert antes[:3] == ("Ana", "Gómez", "28111222")
        assert datos_de(gomez) == antes[:6] + (ACTIVO, False, ["Cajero", "Empleado"])
        assert gomez.password == contrasena

    def test_solo_se_reactiva_un_usuario_dado_de_baja(self, lopez, perez):
        """[CP-1349]"""
        for usuario in (lopez, perez):
            antes = datos_de(usuario)
            with pytest.raises(ValidationError) as rechazo:
                usuario.reactivar()
            assert rechazo.value.messages == [NO_DADO_DE_BAJA]
            assert datos_de(Usuario.objects.get(pk=usuario.pk)) == antes

    def test_un_rol_dado_de_baja_no_vuelve(self, gomez, cajero_rol):
        """[CP-1350]"""
        gomez.roles.add(cajero_rol)

        cajero_rol.dar_baja()
        gomez.reactivar()

        assert datos_de(gomez)[6:] == (ACTIVO, False, ["Empleado"])

    def test_la_reactivacion_relee_el_usuario(self, gomez):
        """[CP-1351]"""
        leido = Usuario.objects.get(pk=gomez.pk)
        Usuario.objects.get(pk=gomez.pk).reactivar()  # otro usuario, mientras tanto

        with pytest.raises(ValidationError) as rechazo:
            leido.reactivar()

        assert rechazo.value.messages == [NO_DADO_DE_BAJA]
        assert datos_de(gomez)[6:8] == (ACTIVO, False)


# ############################################################################
# 13. LA VINCULACIÓN CON GOOGLE — CU-129, CO-140 a CO-142, D-753
# ############################################################################


@pytest.fixture
def diaz(empleado_rol):
    """El usuario activo Díaz, Laura, vinculado a la cuenta de Google "google-laura"."""
    return crear_usuario(
        roles=[empleado_rol],
        nombre_usuario="Laura",
        apellido_usuario="Díaz",
        correo_usuario="laura.diaz@gmail.com",
        id_google_usuario="google-laura",
    )


@pytest.mark.django_db
class TestVinculacionConGoogle:
    @pytest.mark.parametrize(
        "correo", ["juan.personal@gmail.com", "juan.perez@gmail.com"], ids=["otro", "el_suyo"]
    )
    def test_vincular_la_cuenta_de_google(self, perez, diaz, correo):
        """[CP-1362]"""
        antes = datos_de(perez)
        contrasena = perez.password

        perez.vincular_google("google-juan", correo)

        assert Usuario.objects.get(pk=perez.pk).id_google_usuario == "google-juan"
        assert datos_de(perez) == antes
        assert antes[3] == "juan.perez@gmail.com"
        assert perez.password == contrasena

    def test_lo_que_impide_la_vinculacion(self, perez, diaz):
        """[CP-1363]"""
        for usuario, id_google, correo, mensaje in (
            (diaz, "google-otra", "otra@gmail.com", YA_VINCULADA),
            (perez, "google-laura", "otra@gmail.com", DE_OTRA_CUENTA),
            (perez, "google-juan", "laura.diaz@gmail.com", CORREO_DE_OTRA),
        ):
            with pytest.raises(ValidationError) as rechazo:
                usuario.vincular_google(id_google, correo)
            assert rechazo.value.messages == [mensaje], mensaje

        assert Usuario.objects.get(pk=perez.pk).id_google_usuario is None
        assert Usuario.objects.get(pk=diaz.pk).id_google_usuario == "google-laura"

    def test_la_vinculacion_relee_el_usuario(self, perez, diaz):
        """[CP-1364]"""
        leido = Usuario.objects.get(pk=perez.pk)
        Usuario.objects.get(pk=perez.pk).vincular_google("google-juan", "juan.personal@gmail.com")

        with pytest.raises(ValidationError) as rechazo:
            leido.vincular_google("google-otra", "otra@gmail.com")

        assert rechazo.value.messages == [YA_VINCULADA]
        assert Usuario.objects.get(pk=perez.pk).id_google_usuario == "google-juan"


# ############################################################################
# 14. CAJA BLANCA DE LAS OPERACIONES — D-924
# ############################################################################


@pytest.mark.django_db
class TestCajaBlancaConfirmacion:
    @pytest.mark.parametrize(
        "dato",
        [{"dni_usuario": "30123456"}, {"correo_usuario": "juan.perez@gmail.com"}],
        ids=["dni", "correo"],
    )
    def test_la_cuenta_se_creo_por_otro_medio(self, empleado_rol, dato):
        """[CP-1653]"""
        with freeze_time(A_LAS_10):
            registro = Registro.registrar(**DATOS_VALIDOS)
        otra = crear_usuario(**dato)

        with freeze_time(A_LAS_10 + timedelta(minutes=30)):
            rechazado(registro.codigo())

        registro.refresh_from_db()
        assert registro.estado == "Vencido"
        assert list(Usuario.objects.all()) == [otra]


@pytest.mark.django_db(transaction=True)
class TestCajaBlancaRegistroConGoogle:
    @pytest.mark.parametrize(
        "cambio, mensaje",
        [
            ({"dni": "32000000", "correo": "otro@gmail.com"}, YA_GOOGLE),
            ({"id_google": "google-456", "correo": "otro@gmail.com"}, DNI_REPETIDO),
        ],
        ids=["cuenta_de_google", "dni"],
    )
    def test_dos_registros_con_google_a_la_vez(self, cambio, mensaje):
        """[CP-1654]"""
        roles_iniciales()

        esperaba, segunda = segunda_espera(
            lambda: registrar_con_google(),
            lambda: registrar_con_google(**cambio),
        )

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].messages == [mensaje]
        assert list(Usuario.objects.values_list("id_google_usuario", flat=True)) == ["google-123"]
