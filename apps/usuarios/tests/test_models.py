"""
Pruebas del modelo del módulo de Usuarios — Gestión Gama.

Pruebas unitarias del modelo (paso 1 del plan, D-559): los datos y sus reglas,
el estado, el DNI y el correo únicos, la contraseña, los roles, las operaciones
(registrar, confirmar y rechazar el registro, modificar, modificar los roles y
dar de baja), las operaciones simultáneas, el gerente inicial y lo que impide la
base.

Fuentes: CU-42 a CU-44, CU-46, CU-47, CO-49 a CO-53, CO-56 a CO-58, CO-60,
RF-18, RF-20, RF-21, RNF-13, RNF-14, el modelo relacional y las decisiones del
autor D-559 a D-573.

Los nombres de los atributos son los del modelo relacional (D-560); los de las
operaciones, los de D-565 y D-566.
"""

import threading

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction

from apps.roles.models import Rol
from apps.usuarios.models import Usuario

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

PENDIENTE, ACTIVO, INACTIVO = "Pendiente", "Activo", "Inactivo"


# ---------------------------------------------------------------------------- ayudas


def registrar(**cambios):
    """Registra una cuenta con los datos válidos, cambiando los indicados."""
    return Usuario.registrar(**dict(DATOS_VALIDOS, **cambios))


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
        """[CP-1083]"""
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
        usuario = Usuario.registrar(
            **{dato: f"  {valor}  " for dato, valor in DATOS_VALIDOS.items()}
        )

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
            ({"correo": "otro@gmail.com"}, "dni_usuario", DNI_REPETIDO),
            ({"dni": "32000000"}, "correo_usuario", CORREO_REPETIDO),
        ],
        ids=["dni", "correo"],
    )
    def test_dos_registros_con_el_mismo_dato(self, cambio, atributo, mensaje):
        """[CP-1096]"""
        roles_iniciales()

        esperaba, segunda = segunda_espera(registrar, lambda: registrar(**cambio))

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].message_dict == {atributo: [mensaje]}
        assert cantidad() == 1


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
        """[CP-1099] y [CP-1101]"""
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
        """[CP-1135]"""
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
