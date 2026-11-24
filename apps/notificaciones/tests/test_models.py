"""
Pruebas del modelo del módulo de Notificaciones — Gestión Gama.

Pruebas del modelo (paso 1 del plan): la notificación, de un usuario y del
sistema, y sus reglas; sus destinatarios, por el canal "Personal" o "Gestión",
cada uno con su propia lectura, y sus reglas; y el borrado de una notificación
y de un usuario.

Fuentes: CU-116 a CU-118; RNF-10; el modelo relacional (notificacion,
usuario_notificacion) y las decisiones del autor D-1238 a D-1243.

"Validar" es la validación completa del modelo (full_clean): los errores se
verifican por el dato en el que se informan. "Guardar sin validar" escribe
directamente en la base, para verificar sus restricciones: cada valor que la
validación rechaza también lo rechaza la base (D-1243).

Los nombres nuevos (respuesta 1091): los modelos Notificacion (mensaje,
operacion, usuario, nombre_usuario, exito, fecha_hora) y UsuarioNotificacion
(notificacion, usuario, canal, leida).
"""

import pytest
from django.core.exceptions import NON_FIELD_ERRORS, ValidationError
from django.db import IntegrityError, transaction

from apps.notificaciones.models import Notificacion, UsuarioNotificacion

from .conftest import datos_notificacion, en_hora, guardar_destinatario

pytestmark = pytest.mark.django_db


def campos_con_error(instancia):
    """Valida la instancia, que debe rechazarse, y devuelve los datos con error."""
    with pytest.raises(ValidationError) as error:
        instancia.full_clean()
    return set(error.value.message_dict)


def rechaza_la_base(instancia):
    """Guarda la instancia sin validar: la base debe rechazarla."""
    with pytest.raises(IntegrityError), transaction.atomic():
        instancia.save()


def destinatarios(notificacion):
    """Los destinatarios de la notificación: (correo, canal, leída), ordenados."""
    return sorted(
        (d.usuario.correo_usuario, d.canal, d.leida)
        for d in UsuarioNotificacion.objects.filter(notificacion=notificacion)
    )


# ############################################################################
# 1. LA NOTIFICACIÓN — D-1239
# ############################################################################


class TestLaNotificacion:
    def test_guardar_notificaciones(self, cajero):
        """[CP-2200]"""
        alta = Notificacion(**datos_notificacion(cajero))
        modificacion = Notificacion(
            **datos_notificacion(
                cajero,
                mensaje='No se pudo modificar el producto TOR001 "Caja de tornillos 6x40".',
                operacion="Modificación de producto",
                exito=False,
            )
        )
        del_sistema = Notificacion(
            **datos_notificacion(
                None,
                mensaje="Se dieron de baja 2 lotes vencidos.",
                operacion="Vencimiento de lotes",
            )
        )
        for notificacion in (alta, modificacion, del_sistema):
            notificacion.full_clean()
            notificacion.save()

        assert [
            (n.mensaje, n.operacion, n.usuario, n.nombre_usuario, n.exito, n.fecha_hora)
            for n in Notificacion.objects.order_by("pk")
        ] == [
            (
                'Ana Prueba dio de alta el producto TOR001 "Caja de tornillos 6x40".',
                "Alta de producto",
                cajero,
                "Ana Prueba",
                True,
                en_hora(23, 11, 10),
            ),
            (
                'No se pudo modificar el producto TOR001 "Caja de tornillos 6x40".',
                "Modificación de producto",
                cajero,
                "Ana Prueba",
                False,
                en_hora(23, 11, 10),
            ),
            (
                "Se dieron de baja 2 lotes vencidos.",
                "Vencimiento de lotes",
                None,
                "Sistema",
                True,
                en_hora(23, 11, 10),
            ),
        ]

    @pytest.mark.parametrize(
        ("cambios", "dato"),
        [
            ({"mensaje": ""}, "mensaje"),
            ({"operacion": ""}, "operacion"),
            ({"usuario": None, "nombre_usuario": "Ana Prueba"}, "nombre_usuario"),
        ],
    )
    def test_las_reglas_de_la_notificacion(self, cajero, cambios, dato):
        """[CP-2201]"""
        cambios = dict(cambios)
        notificacion = Notificacion(**datos_notificacion(cambios.pop("usuario", cajero), **cambios))

        # Paso 1: el modelo la rechaza, en el dato que corresponde.
        assert dato in campos_con_error(notificacion)

        # Paso 2: la base también.
        rechaza_la_base(notificacion)
        assert Notificacion.objects.count() == 0


# ############################################################################
# 2. LOS DESTINATARIOS — D-1240, D-1241
# ############################################################################


class TestLosDestinatarios:
    def test_los_destinatarios_y_su_lectura(self, alta, gerente, cajero, cajero2):
        """[CP-2202]"""
        # Paso 1: cuatro destinatarios, sin indicar si la leyeron.
        nuevos = [
            UsuarioNotificacion(notificacion=alta, usuario=cajero, canal="Personal"),
            UsuarioNotificacion(notificacion=alta, usuario=cajero2, canal="Personal"),
            UsuarioNotificacion(notificacion=alta, usuario=gerente, canal="Personal"),
            UsuarioNotificacion(notificacion=alta, usuario=gerente, canal="Gestión"),
        ]
        for destinatario in nuevos:
            destinatario.full_clean()
            destinatario.save()
        assert destinatarios(alta) == [
            ("cajero1@gama.com", "Personal", False),
            ("cajero2@gama.com", "Personal", False),
            ("gerente@gama.com", "Gestión", False),
            ("gerente@gama.com", "Personal", False),
        ]

        # Paso 2: cajero1 la lee; las demás siguen sin leer.
        de_cajero = UsuarioNotificacion.objects.get(notificacion=alta, usuario=cajero)
        de_cajero.leida = True
        de_cajero.save()
        assert destinatarios(alta) == [
            ("cajero1@gama.com", "Personal", True),
            ("cajero2@gama.com", "Personal", False),
            ("gerente@gama.com", "Gestión", False),
            ("gerente@gama.com", "Personal", False),
        ]

        # Paso 3: la gerente la lee por "Gestión"; la suya por "Personal" sigue sin leer.
        de_gestion = UsuarioNotificacion.objects.get(
            notificacion=alta, usuario=gerente, canal="Gestión"
        )
        de_gestion.leida = True
        de_gestion.save()
        assert destinatarios(alta) == [
            ("cajero1@gama.com", "Personal", True),
            ("cajero2@gama.com", "Personal", False),
            ("gerente@gama.com", "Gestión", True),
            ("gerente@gama.com", "Personal", False),
        ]

    def test_dos_veces_al_mismo_usuario_por_el_mismo_canal(self, alta, cajero):
        """[CP-2203]"""
        guardar_destinatario(alta, cajero)
        repetido = UsuarioNotificacion(notificacion=alta, usuario=cajero, canal="Personal")

        # Paso 1: el modelo lo rechaza.
        assert NON_FIELD_ERRORS in campos_con_error(repetido)

        # Paso 2: la base también; queda un solo destinatario.
        rechaza_la_base(repetido)
        assert destinatarios(alta) == [("cajero1@gama.com", "Personal", False)]

    def test_un_canal_que_no_existe(self, alta, cajero, cajero2):
        """[CP-2203]"""
        guardar_destinatario(alta, cajero)
        otro_canal = UsuarioNotificacion(notificacion=alta, usuario=cajero2, canal="Auditoría")

        # Paso 1: el modelo lo rechaza, en el canal.
        assert "canal" in campos_con_error(otro_canal)

        # Paso 2: la base también; queda un solo destinatario.
        rechaza_la_base(otro_canal)
        assert destinatarios(alta) == [("cajero1@gama.com", "Personal", False)]


# ############################################################################
# 3. EL BORRADO — D-1242
# ############################################################################


class TestElBorrado:
    def test_borrar_notificaciones_y_usuarios(self, alta, modificacion, gerente, cajero, cajero2):
        """[CP-2204]"""
        for notificacion in (alta, modificacion):
            guardar_destinatario(notificacion, cajero)
            guardar_destinatario(notificacion, cajero2)
            guardar_destinatario(notificacion, gerente, "Gestión")

        # Paso 1: borrar "Alta de producto" (como lo hará el sistema al mes).
        alta.delete()
        assert list(Notificacion.objects.all()) == [modificacion]
        assert not UsuarioNotificacion.objects.filter(notificacion_id=alta.pk).exists()
        assert destinatarios(modificacion) == [
            ("cajero1@gama.com", "Personal", False),
            ("cajero2@gama.com", "Personal", False),
            ("gerente@gama.com", "Gestión", False),
        ]

        # Paso 2: borrar a cajero1; la notificación sigue diciendo quién la causó.
        numero = cajero.pk
        cajero.delete()
        assert destinatarios(modificacion) == [
            ("cajero2@gama.com", "Personal", False),
            ("gerente@gama.com", "Gestión", False),
        ]
        modificacion = Notificacion.objects.get(pk=modificacion.pk)
        assert (modificacion.mensaje, modificacion.usuario_id, modificacion.nombre_usuario) == (
            'No se pudo modificar el producto TOR001 "Caja de tornillos 6x40".',
            numero,
            "Ana Prueba",
        )
