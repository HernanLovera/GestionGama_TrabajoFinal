"""
Pruebas de las tablas del módulo de Proveedores — Gestión Gama.

Pruebas unitarias del modelo (paso 1 del plan, D-795): que cada tabla de las
consultas de disponibilidad y del catálogo guarde sus datos, los datos
obligatorios, los largos máximos, las opciones, los valores válidos, las reglas
que relacionan sus datos, las unicidades y los borrados.

Fuentes: CU-27, CU-32 a CU-36; CO-37 a CO-42, CO-128 a CO-130; RF-07 a RF-10;
el modelo relacional (Consulta, RespuestaProveedor, ItemConsulta,
CatalogoPrecios, ItemCatalogoPrecios, ArchivoExcel) y las decisiones del autor
D-778 y D-780 a D-795.

"Validar" es la validación completa del modelo (full_clean): los errores se
verifican por el dato en el que se informan, no por su texto. "Guardar sin
validar" escribe directamente en la base, para verificar sus restricciones:
cada valor que la validación rechaza también lo rechaza la base, y los valores
válidos límite también los acepta.
"""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from apps.proveedores.models import (
    ArchivoExcel,
    CatalogoPrecios,
    Consulta,
    ItemCatalogoPrecios,
    ItemConsulta,
    RespuestaProveedor,
)

from .conftest import (
    AUTOMATICA,
    DISPONIBLE,
    RESPONDIDA,
    datos_archivo,
    datos_consulta,
    datos_item_catalogo,
    datos_item_consulta,
    datos_respuesta,
    en_hora,
    huella,
)

pytestmark = pytest.mark.django_db


def campos_con_error(instancia):
    """Valida la instancia, que debe rechazarse, y devuelve los datos con error."""
    with pytest.raises(ValidationError) as error:
        instancia.full_clean()
    return set(error.value.message_dict)


def rechaza_la_validacion(instancia):
    """Valida la instancia: debe rechazarse (el dato del error no se verifica)."""
    with pytest.raises(ValidationError):
        instancia.full_clean()


def sin_errores(instancia):
    """Valida la instancia, que debe aceptarse."""
    instancia.full_clean()


def rechaza_la_base(instancia):
    """Guarda la instancia sin validar: la base debe rechazarla."""
    with pytest.raises(IntegrityError), transaction.atomic():
        instancia.save()


def acepta_la_base(instancia):
    """Guarda la instancia sin validar: la base debe aceptarla."""
    instancia.save()
    assert type(instancia).objects.filter(pk=instancia.pk).exists()


# ############################################################################
# 5. CONSULTA — MR Consulta, CO-37, CO-41, D-778, D-780 a D-783
# ############################################################################


class TestConsulta:
    def test_guarda_sus_datos(self, empleado):
        """[CP-1411] paso 1"""
        Consulta.objects.create(**datos_consulta(empleado))

        consulta = Consulta.objects.get(cod_consulta="CON-00000001")
        assert consulta.usuario == empleado
        assert consulta.es_automatica is False
        assert consulta.fecha_hora_creacion == en_hora(10, 9)
        assert consulta.fecha_hora_expiracion == en_hora(12, 9)
        assert consulta.mensaje == "Necesitamos reponer stock."
        assert consulta.estado == "Pendiente"

    def test_guarda_una_automatica(self, db):
        """[CP-1411] paso 2"""
        Consulta.objects.create(**datos_consulta(None, **AUTOMATICA))

        consulta = Consulta.objects.get(cod_consulta="CON-00000001")
        assert consulta.usuario is None
        assert consulta.es_automatica is True
        assert not consulta.mensaje

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"cod_consulta": ""}, "cod_consulta"),
            ({"fecha_hora_creacion": None}, "fecha_hora_creacion"),
            ({"fecha_hora_expiracion": None}, "fecha_hora_expiracion"),
            ({"estado": ""}, "estado"),
            ({"cod_consulta": "C" * 31}, "cod_consulta"),
            ({"mensaje": "x" * 201}, "mensaje"),
        ],
    )
    def test_datos_obligatorios_y_largos(self, empleado, cambios, campo):
        """[CP-1412] pasos 1 a 6"""
        assert campo in campos_con_error(Consulta(**datos_consulta(empleado, **cambios)))

    def test_mensaje_de_200(self, empleado):
        """[CP-1412] paso 7"""
        sin_errores(Consulta(**datos_consulta(empleado, mensaje="x" * 200)))

    @pytest.mark.parametrize(
        "codigo",
        ["hola", "CON-1", "CON-000000001", "CON-0000000A", "con-00000001", "PED-00000001"],
    )
    def test_codigo_invalido(self, empleado, codigo):
        """[CP-1413] pasos 1 y 2"""
        consulta = Consulta(**datos_consulta(empleado, cod_consulta=codigo))
        assert campos_con_error(consulta) == {"cod_consulta"}
        rechaza_la_base(Consulta(**datos_consulta(empleado, cod_consulta=codigo)))

    @pytest.mark.parametrize("codigo", ["CON-00000001", "CON-99999999"])
    def test_codigo_valido(self, empleado, codigo):
        """[CP-1413] paso 3"""
        sin_errores(Consulta(**datos_consulta(empleado, cod_consulta=codigo)))
        acepta_la_base(Consulta(**datos_consulta(empleado, cod_consulta=codigo)))

    def test_codigo_unico(self, empleado):
        """[CP-1414]"""
        Consulta.objects.create(**datos_consulta(empleado))

        rechaza_la_validacion(Consulta(**datos_consulta(empleado)))
        rechaza_la_base(Consulta(**datos_consulta(empleado)))
        assert Consulta.objects.count() == 1

    def test_la_manual_tiene_usuario(self, db):
        """[CP-1415] pasos 1 y 2"""
        assert campos_con_error(Consulta(**datos_consulta(None))) == {"usuario"}
        rechaza_la_base(Consulta(**datos_consulta(None)))

    def test_la_automatica_no_tiene_usuario(self, db):
        """[CP-1415] paso 3"""
        sin_errores(Consulta(**datos_consulta(None, **AUTOMATICA)))
        acepta_la_base(Consulta(**datos_consulta(None, **AUTOMATICA)))

    def test_la_manual_tiene_mensaje(self, empleado):
        """[CP-1416] pasos 1 y 2"""
        assert campos_con_error(Consulta(**datos_consulta(empleado, mensaje=""))) == {"mensaje"}
        rechaza_la_base(Consulta(**datos_consulta(empleado, mensaje="")))

    def test_la_automatica_no_tiene_mensaje(self, db):
        """[CP-1416] pasos 3 y 4"""
        con_mensaje = {**AUTOMATICA, "mensaje": "Reponer"}
        assert campos_con_error(Consulta(**datos_consulta(None, **con_mensaje))) == {"mensaje"}
        rechaza_la_base(Consulta(**datos_consulta(None, **con_mensaje)))

    @pytest.mark.parametrize(
        "diferencia",
        [timedelta(hours=47, minutes=59), timedelta(hours=48, minutes=1), timedelta(0)],
        ids=["47h59", "48h01", "sin_plazo"],
    )
    def test_vencimiento_distinto_de_48_horas(self, empleado, diferencia):
        """[CP-1417] pasos 1 a 3"""
        datos = datos_consulta(empleado, fecha_hora_expiracion=en_hora(10, 9) + diferencia)
        assert campos_con_error(Consulta(**datos)) == {"fecha_hora_expiracion"}
        rechaza_la_base(Consulta(**datos))

    def test_vencimiento_a_las_48_horas(self, empleado):
        """[CP-1417] paso 4"""
        datos = datos_consulta(
            empleado,
            fecha_hora_creacion=en_hora(10, 9, 30),
            fecha_hora_expiracion=en_hora(12, 9, 30),
        )
        sin_errores(Consulta(**datos))
        acepta_la_base(Consulta(**datos))

    # Respondida es un estado válido desde el paso 9 (D-975).
    @pytest.mark.parametrize("estado", ["Abierta", "Cancelada"])
    def test_estado_invalido(self, empleado, estado):
        """[CP-1418] pasos 1 y 2"""
        assert campos_con_error(Consulta(**datos_consulta(empleado, estado=estado))) == {"estado"}
        rechaza_la_base(Consulta(**datos_consulta(empleado, estado=estado)))

    @pytest.mark.parametrize("estado", ["Pendiente", "Respondida", "Finalizada", "Errónea"])
    def test_estados_validos(self, empleado, estado):
        """[CP-1418] paso 3"""
        sin_errores(Consulta(**datos_consulta(empleado, estado=estado)))
        acepta_la_base(Consulta(**datos_consulta(empleado, estado=estado)))


# ############################################################################
# 6. RESPUESTA DEL PROVEEDOR — MR RespuestaProveedor, CO-38, CO-130, D-784 a D-787
# ############################################################################


class TestRespuestaProveedor:
    def test_guarda_sus_datos(self, perez, consulta):
        """[CP-1419] paso 1"""
        RespuestaProveedor.objects.create(**datos_respuesta(perez, consulta))

        respuesta = RespuestaProveedor.objects.get()
        assert respuesta.proveedor == perez
        assert respuesta.consulta == consulta
        assert respuesta.precio_total_consulta is None
        assert respuesta.estado == "Pendiente"
        assert respuesta.codigo_enlace == huella("CON-00000001-%d" % perez.pk)
        assert respuesta.enviado is True
        assert respuesta.fecha_hora_respuesta is None

    def test_guarda_una_respondida(self, perez, consulta):
        """[CP-1419] paso 2"""
        RespuestaProveedor.objects.create(**datos_respuesta(perez, consulta, **RESPONDIDA))

        respuesta = RespuestaProveedor.objects.get()
        assert respuesta.estado == "Respondida"
        assert respuesta.fecha_hora_respuesta == en_hora(11, 15)
        assert respuesta.precio_total_consulta == Decimal("1500.00")

    def test_guarda_una_no_enviada(self, perez, consulta):
        """[CP-1419] paso 3"""
        RespuestaProveedor.objects.create(**datos_respuesta(perez, consulta, enviado=False))

        assert RespuestaProveedor.objects.get().enviado is False

    def test_guarda_una_respondida_sin_oferta(self, perez, consulta):
        """[CP-1419] paso 4"""
        sin_oferta = {**RESPONDIDA, "precio_total_consulta": None}
        RespuestaProveedor.objects.create(**datos_respuesta(perez, consulta, **sin_oferta))

        respuesta = RespuestaProveedor.objects.get()
        assert respuesta.estado == "Respondida"
        assert respuesta.precio_total_consulta is None

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"proveedor": None}, "proveedor"),
            ({"consulta": None}, "consulta"),
            ({"estado": ""}, "estado"),
            ({"codigo_enlace": ""}, "codigo_enlace"),
            ({"codigo_enlace": "a" * 65}, "codigo_enlace"),
        ],
    )
    def test_datos_obligatorios_y_largos(self, perez, consulta, cambios, campo):
        """[CP-1420]"""
        respuesta = RespuestaProveedor(**datos_respuesta(perez, consulta, **cambios))
        assert campo in campos_con_error(respuesta)

    def test_un_proveedor_por_consulta(self, perez, lopez, consulta, respuesta):
        """[CP-1421]"""
        otra = {"codigo_enlace": huella("otro código")}
        rechaza_la_validacion(RespuestaProveedor(**datos_respuesta(perez, consulta, **otra)))
        rechaza_la_base(RespuestaProveedor(**datos_respuesta(perez, consulta, **otra)))
        acepta_la_base(RespuestaProveedor(**datos_respuesta(lopez, consulta, **otra)))

    def test_codigo_del_enlace_unico(self, lopez, consulta, respuesta):
        """[CP-1422]"""
        mismo = {"codigo_enlace": respuesta.codigo_enlace}
        rechaza_la_validacion(RespuestaProveedor(**datos_respuesta(lopez, consulta, **mismo)))
        rechaza_la_base(RespuestaProveedor(**datos_respuesta(lopez, consulta, **mismo)))

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({**RESPONDIDA, "fecha_hora_respuesta": None}, "fecha_hora_respuesta"),
            ({"fecha_hora_respuesta": en_hora(11, 15)}, "fecha_hora_respuesta"),
            ({"precio_total_consulta": Decimal("1500.00")}, "precio_total_consulta"),
        ],
        ids=["respondida_sin_fecha", "pendiente_con_fecha", "pendiente_con_precio"],
    )
    def test_datos_segun_el_estado(self, perez, consulta, cambios, campo):
        """[CP-1423] pasos 1 a 6"""
        datos = datos_respuesta(perez, consulta, **cambios)
        assert campos_con_error(RespuestaProveedor(**datos)) == {campo}
        rechaza_la_base(RespuestaProveedor(**datos))

    @pytest.mark.parametrize("estado", ["Finalizada", "Rechazada"])
    def test_estado_invalido(self, perez, consulta, estado):
        """[CP-1424] pasos 1 y 2"""
        datos = datos_respuesta(perez, consulta, estado=estado)
        assert campos_con_error(RespuestaProveedor(**datos)) == {"estado"}
        rechaza_la_base(RespuestaProveedor(**datos))

    @pytest.mark.parametrize("cambios", [{}, RESPONDIDA], ids=["pendiente", "respondida"])
    def test_estados_validos(self, perez, consulta, cambios):
        """[CP-1424] paso 3"""
        sin_errores(RespuestaProveedor(**datos_respuesta(perez, consulta, **cambios)))
        acepta_la_base(RespuestaProveedor(**datos_respuesta(perez, consulta, **cambios)))

    @pytest.mark.parametrize("precio", ["-0.01", "1500.001", "100000000.00"])
    def test_precio_total_invalido(self, perez, consulta, precio):
        """[CP-1425] pasos 1 a 3"""
        cambios = {**RESPONDIDA, "precio_total_consulta": Decimal(precio)}
        respuesta = RespuestaProveedor(**datos_respuesta(perez, consulta, **cambios))
        assert campos_con_error(respuesta) == {"precio_total_consulta"}

    def test_precio_total_negativo_en_la_base(self, perez, consulta):
        """[CP-1425] paso 4"""
        cambios = {**RESPONDIDA, "precio_total_consulta": Decimal("-0.01")}
        rechaza_la_base(RespuestaProveedor(**datos_respuesta(perez, consulta, **cambios)))

    def test_precio_total_maximo(self, perez, consulta):
        """[CP-1425] paso 5"""
        cambios = {**RESPONDIDA, "precio_total_consulta": Decimal("99999999.99")}
        sin_errores(RespuestaProveedor(**datos_respuesta(perez, consulta, **cambios)))
        acepta_la_base(RespuestaProveedor(**datos_respuesta(perez, consulta, **cambios)))


# ############################################################################
# 7. ITEM DE LA CONSULTA — MR ItemConsulta, CO-40, CO-129, D-788, D-789
# ############################################################################


class TestItemConsulta:
    def test_guarda_sus_datos(self, respuesta, tornillos):
        """[CP-1426] paso 1"""
        ItemConsulta.objects.create(**datos_item_consulta(respuesta, tornillos))

        item = ItemConsulta.objects.get()
        assert item.respuesta == respuesta
        assert item.producto.pk == tornillos.pk
        assert item.cant_solicitada == 20
        assert item.hay_disponible is None
        assert item.precio_unit is None
        assert item.precio_total is None

    def test_guarda_uno_disponible(self, respuesta, tornillos):
        """[CP-1426] paso 2"""
        ItemConsulta.objects.create(**datos_item_consulta(respuesta, tornillos, **DISPONIBLE))

        item = ItemConsulta.objects.get()
        assert item.hay_disponible is True
        assert item.precio_unit == Decimal("75.00")
        assert item.precio_total == Decimal("1500.00")

    def test_guarda_uno_no_disponible(self, respuesta, tornillos):
        """[CP-1426] paso 3"""
        ItemConsulta.objects.create(
            **datos_item_consulta(respuesta, tornillos, hay_disponible=False)
        )

        assert ItemConsulta.objects.get().hay_disponible is False

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"respuesta": None}, "respuesta"),
            ({"producto": None}, "producto"),
            ({"cant_solicitada": None}, "cant_solicitada"),
        ],
    )
    def test_datos_obligatorios(self, respuesta, tornillos, cambios, campo):
        """[CP-1427]"""
        item = ItemConsulta(**datos_item_consulta(respuesta, tornillos, **cambios))
        assert campo in campos_con_error(item)

    @pytest.mark.parametrize("cantidad", [0, -1, 100001])
    def test_cantidad_invalida(self, respuesta, tornillos, cantidad):
        """[CP-1428] pasos 1 a 4, 7 y 8"""
        datos = datos_item_consulta(respuesta, tornillos, cant_solicitada=cantidad)
        assert campos_con_error(ItemConsulta(**datos)) == {"cant_solicitada"}
        rechaza_la_base(ItemConsulta(**datos))

    def test_cantidad_con_decimales(self, respuesta, tornillos):
        """[CP-1428] paso 5"""
        datos = datos_item_consulta(respuesta, tornillos, cant_solicitada="2.5")
        assert campos_con_error(ItemConsulta(**datos)) == {"cant_solicitada"}

    @pytest.mark.parametrize("cantidad", [1, 100000])
    def test_cantidades_limite(self, respuesta, tornillos, cantidad):
        """[CP-1428] pasos 6 y 9"""
        datos = datos_item_consulta(respuesta, tornillos, cant_solicitada=cantidad)
        sin_errores(ItemConsulta(**datos))
        acepta_la_base(ItemConsulta(**datos))

    def test_un_producto_por_respuesta(self, perez, lopez, consulta, respuesta, tornillos):
        """[CP-1429]"""
        ItemConsulta.objects.create(**datos_item_consulta(respuesta, tornillos))
        de_lopez = RespuestaProveedor.objects.create(
            **datos_respuesta(lopez, consulta, codigo_enlace=huella("lopez"))
        )

        rechaza_la_validacion(ItemConsulta(**datos_item_consulta(respuesta, tornillos)))
        rechaza_la_base(ItemConsulta(**datos_item_consulta(respuesta, tornillos)))
        acepta_la_base(ItemConsulta(**datos_item_consulta(de_lopez, tornillos)))

    @pytest.mark.parametrize(
        "cambios, campos",
        [
            ({"precio_unit": Decimal("75.00")}, {"precio_unit"}),
            ({"precio_total": Decimal("1500.00")}, {"precio_total"}),
            ({**DISPONIBLE, "hay_disponible": False}, {"precio_unit", "precio_total"}),
            ({**DISPONIBLE, "precio_unit": None}, {"precio_unit"}),
            ({**DISPONIBLE, "precio_total": None}, {"precio_total"}),
            ({**DISPONIBLE, "precio_unit": Decimal("0.00")}, {"precio_unit"}),
            ({**DISPONIBLE, "precio_total": Decimal("-0.01")}, {"precio_total"}),
        ],
        ids=[
            "sin_responder_con_precio_unit",
            "sin_responder_con_precio_total",
            "no_disponible_con_precios",
            "disponible_sin_precio_unit",
            "disponible_sin_precio_total",
            "disponible_precio_unit_cero",
            "disponible_precio_total_negativo",
        ],
    )
    def test_precios_segun_la_disponibilidad(self, respuesta, tornillos, cambios, campos):
        """[CP-1430] pasos 1 a 7"""
        datos = datos_item_consulta(respuesta, tornillos, **cambios)
        assert campos_con_error(ItemConsulta(**datos)) == campos
        rechaza_la_base(ItemConsulta(**datos))

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({**DISPONIBLE, "precio_unit": Decimal("75.001")}, "precio_unit"),
            ({**DISPONIBLE, "precio_total": Decimal("100000000.00")}, "precio_total"),
        ],
        ids=["tres_decimales", "mas_del_maximo"],
    )
    def test_precio_con_decimales_o_largo_invalido(self, respuesta, tornillos, cambios, campo):
        """[CP-1430] pasos 8 y 9"""
        datos = datos_item_consulta(respuesta, tornillos, **cambios)
        assert campos_con_error(ItemConsulta(**datos)) == {campo}

    @pytest.mark.parametrize(
        "cambios",
        [
            {},
            {"hay_disponible": False},
            DISPONIBLE,
            {**DISPONIBLE, "precio_unit": Decimal("0.01"), "precio_total": Decimal("99999999.99")},
        ],
        ids=["sin_responder", "no_disponible", "disponible", "limites"],
    )
    def test_precios_validos(self, respuesta, tornillos, cambios):
        """[CP-1430] pasos 10 a 13"""
        sin_errores(ItemConsulta(**datos_item_consulta(respuesta, tornillos, **cambios)))
        acepta_la_base(ItemConsulta(**datos_item_consulta(respuesta, tornillos, **cambios)))


# ############################################################################
# 8. CATÁLOGO DE PRECIOS — MR CatalogoPrecios, ItemCatalogoPrecios, D-790 a D-792
# ############################################################################


class TestCatalogoDePrecios:
    def test_guarda_sus_datos(self, perez):
        """[CP-1431] paso 1"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)

        assert CatalogoPrecios.objects.get().proveedor == perez
        assert catalogo.pk

    def test_un_catalogo_por_proveedor(self, perez, lopez):
        """[CP-1431] pasos 2 y 3"""
        CatalogoPrecios.objects.create(proveedor=perez)

        rechaza_la_validacion(CatalogoPrecios(proveedor=perez))
        rechaza_la_base(CatalogoPrecios(proveedor=perez))
        acepta_la_base(CatalogoPrecios(proveedor=lopez))

    def test_item_guarda_sus_datos(self, perez):
        """[CP-1432] paso 1"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        ItemCatalogoPrecios.objects.create(**datos_item_catalogo(catalogo))

        item = ItemCatalogoPrecios.objects.get()
        assert item.catalogo == catalogo
        assert item.cod_producto == "TOR001"
        assert item.nombre_producto == "Caja de tornillos 6x40"
        assert item.precio_compra == Decimal("950.00")

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"catalogo": None}, "catalogo"),
            ({"precio_compra": None}, "precio_compra"),
            ({"cod_producto": "T" * 21}, "cod_producto"),
            ({"cod_producto": "TOR-001"}, "cod_producto"),
            ({"nombre_producto": "n" * 301}, "nombre_producto"),
        ],
    )
    def test_item_datos_obligatorios_y_largos(self, perez, cambios, campo):
        """[CP-1432] pasos 2, 4 a 6 y 10"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        item = ItemCatalogoPrecios(**datos_item_catalogo(catalogo, **cambios))
        assert campo in campos_con_error(item)

    def test_item_sin_codigo_del_sistema(self, perez):
        """[CP-1432] paso 3"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        # El código del sistema puede quedar vacío: no se encontró el producto (D-952).
        sin_codigo = ItemCatalogoPrecios(**datos_item_catalogo(catalogo, cod_producto=""))
        sin_errores(sin_codigo)
        acepta_la_base(sin_codigo)

    def test_item_sin_precio_en_la_base(self, perez):
        """[CP-1432] paso 7"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        rechaza_la_base(ItemCatalogoPrecios(**datos_item_catalogo(catalogo, precio_compra=None)))

    def test_item_largos_maximos_y_sin_nombre(self, perez):
        """[CP-1432] pasos 8 y 9"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        largos = {"cod_producto": "T" * 20, "nombre_producto": "n" * 300}
        sin_errores(ItemCatalogoPrecios(**datos_item_catalogo(catalogo, **largos)))
        # El nombre es obligatorio (D-968): antes, se aceptaba vacío.
        sin_nombre = {"cod_producto": "TOR002", "nombre_producto": ""}
        assert "nombre_producto" in campos_con_error(
            ItemCatalogoPrecios(**datos_item_catalogo(catalogo, **sin_nombre))
        )
        rechaza_la_base(ItemCatalogoPrecios(**datos_item_catalogo(catalogo, **sin_nombre)))

    def test_el_nombre_obligatorio(self, perez):
        """[CP-1770]"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        sin_nombre = ItemCatalogoPrecios(
            **datos_item_catalogo(catalogo, cod_prod_prov="LT-01", nombre_producto="")
        )

        with pytest.raises(ValidationError) as error:
            sin_nombre.full_clean()
        assert error.value.message_dict["nombre_producto"] == ["El nombre es obligatorio."]
        rechaza_la_base(sin_nombre)

    @pytest.mark.parametrize("precio", ["-0.01", "950.001", "100000000.00"])
    def test_item_precio_invalido(self, perez, precio):
        """[CP-1433] pasos 1 a 3"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        item = ItemCatalogoPrecios(**datos_item_catalogo(catalogo, precio_compra=Decimal(precio)))
        assert campos_con_error(item) == {"precio_compra"}

    def test_item_precio_negativo_en_la_base(self, perez):
        """[CP-1433] paso 4"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        negativo = {"precio_compra": Decimal("-0.01")}
        rechaza_la_base(ItemCatalogoPrecios(**datos_item_catalogo(catalogo, **negativo)))

    @pytest.mark.parametrize("precio", ["0.00", "99999999.99"])
    def test_item_precios_limite_validos(self, perez, precio):
        """[CP-1433] pasos 5 y 6"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        datos = datos_item_catalogo(catalogo, precio_compra=Decimal(precio))
        sin_errores(ItemCatalogoPrecios(**datos))
        acepta_la_base(ItemCatalogoPrecios(**datos))

    def test_codigo_unico_en_cada_catalogo(self, perez, lopez):
        """[CP-1434]"""
        de_perez = CatalogoPrecios.objects.create(proveedor=perez)
        de_lopez = CatalogoPrecios.objects.create(proveedor=lopez)
        ItemCatalogoPrecios.objects.create(**datos_item_catalogo(de_perez))

        rechaza_la_validacion(ItemCatalogoPrecios(**datos_item_catalogo(de_perez)))
        rechaza_la_base(ItemCatalogoPrecios(**datos_item_catalogo(de_perez)))
        acepta_la_base(ItemCatalogoPrecios(**datos_item_catalogo(de_lopez)))


# ############################################################################
# 9. ARCHIVO DEL CATÁLOGO — MR ArchivoExcel, CU-27 paso 4, D-793
# ############################################################################


class TestArchivoDelCatalogo:
    def test_guarda_sus_datos(self, perez):
        """[CP-1435]"""
        ArchivoExcel.objects.create(**datos_archivo(perez))

        archivo = ArchivoExcel.objects.get()
        assert archivo.proveedor == perez
        assert archivo.archivo.name == "catalogos/lista_perez.xlsx"
        assert archivo.nombre_archivo == "lista_perez.xlsx"
        assert archivo.hash_sha256 == huella("contenido de lista_perez.xlsx")
        assert archivo.fecha_subida == en_hora(10, 9)
        assert archivo.mas_reciente is True

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"proveedor": None}, "proveedor"),
            ({"archivo": ""}, "archivo"),
            ({"nombre_archivo": ""}, "nombre_archivo"),
            ({"hash_sha256": ""}, "hash_sha256"),
            ({"fecha_subida": None}, "fecha_subida"),
            ({"archivo": "catalogos/" + "a" * 91}, "archivo"),
            ({"nombre_archivo": "a" * 101}, "nombre_archivo"),
            ({"hash_sha256": "a" * 71}, "hash_sha256"),
        ],
    )
    def test_datos_obligatorios_y_largos(self, perez, cambios, campo):
        """[CP-1436] pasos 1 a 8"""
        assert campo in campos_con_error(ArchivoExcel(**datos_archivo(perez, **cambios)))

    def test_largos_maximos(self, perez):
        """[CP-1436] paso 9"""
        largos = {
            "archivo": "catalogos/" + "a" * 90,
            "nombre_archivo": "a" * 100,
            "hash_sha256": "a" * 70,
        }
        sin_errores(ArchivoExcel(**datos_archivo(perez, **largos)))

    def test_un_solo_archivo_mas_reciente_por_proveedor(self, perez, lopez):
        """[CP-1437]"""
        ArchivoExcel.objects.create(**datos_archivo(perez))

        rechaza_la_validacion(ArchivoExcel(**datos_archivo(perez)))
        rechaza_la_base(ArchivoExcel(**datos_archivo(perez)))
        acepta_la_base(ArchivoExcel(**datos_archivo(perez, mas_reciente=False)))
        acepta_la_base(ArchivoExcel(**datos_archivo(perez, mas_reciente=False)))
        acepta_la_base(ArchivoExcel(**datos_archivo(lopez)))


# ############################################################################
# 10. BORRADOS — D-794
# ############################################################################


class TestBorrados:
    """
    Cada caso arma solo el dato que se borra y el único que lo usa: así, si esa
    relación permitiera el borrado, ninguna otra lo impediría.
    """

    def proveedor_de_una_respuesta(self, request):
        respuesta = request.getfixturevalue("respuesta")
        return respuesta.proveedor, respuesta

    def consulta_de_una_respuesta(self, request):
        respuesta = request.getfixturevalue("respuesta")
        return respuesta.consulta, respuesta

    def respuesta_de_un_item(self, request):
        respuesta = request.getfixturevalue("respuesta")
        tornillos = request.getfixturevalue("tornillos")
        return respuesta, ItemConsulta.objects.create(**datos_item_consulta(respuesta, tornillos))

    def producto_de_un_item(self, request):
        respuesta = request.getfixturevalue("respuesta")
        tornillos = request.getfixturevalue("tornillos")
        return tornillos, ItemConsulta.objects.create(**datos_item_consulta(respuesta, tornillos))

    def usuario_de_una_consulta(self, request):
        consulta = request.getfixturevalue("consulta")
        return consulta.usuario, consulta

    def proveedor_de_un_catalogo(self, request):
        perez = request.getfixturevalue("perez")
        return perez, CatalogoPrecios.objects.create(proveedor=perez)

    def catalogo_de_un_item(self, request):
        catalogo = CatalogoPrecios.objects.create(proveedor=request.getfixturevalue("perez"))
        return catalogo, ItemCatalogoPrecios.objects.create(**datos_item_catalogo(catalogo))

    def proveedor_de_un_archivo(self, request):
        perez = request.getfixturevalue("perez")
        return perez, ArchivoExcel.objects.create(**datos_archivo(perez))

    @pytest.mark.parametrize(
        "caso",
        [
            "proveedor_de_una_respuesta",
            "consulta_de_una_respuesta",
            "respuesta_de_un_item",
            "producto_de_un_item",
            "usuario_de_una_consulta",
            "proveedor_de_un_catalogo",
            "catalogo_de_un_item",
            "proveedor_de_un_archivo",
        ],
    )
    def test_no_se_borra_lo_que_esta_referenciado(self, request, caso):
        """[CP-1438]"""
        borrado, quien_lo_usa = getattr(self, caso)(request)

        with pytest.raises(ProtectedError), transaction.atomic():
            type(borrado).objects.filter(pk=borrado.pk).delete()

        assert type(borrado).objects.filter(pk=borrado.pk).exists()
        assert type(quien_lo_usa).objects.filter(pk=quien_lo_usa.pk).exists()


# ############################################################################
# 17. EL CÓDIGO DEL PROVEEDOR Y LA COMPARACIÓN POR NOMBRE — D-952
# ############################################################################


class TestElItemConElCodigoDelProveedor:
    def test_el_item_con_el_codigo_del_proveedor(self, perez, lopez):
        """[CP-1710]"""
        catalogo = CatalogoPrecios.objects.create(proveedor=perez)
        ItemCatalogoPrecios.objects.create(**datos_item_catalogo(catalogo))  # LT-01/b, TOR001

        # 1 y 2. El código del proveedor es obligatorio, de hasta 50, tal como viene.
        sin_codigo = ItemCatalogoPrecios(**datos_item_catalogo(catalogo, cod_prod_prov=""))
        assert "cod_prod_prov" in campos_con_error(sin_codigo)
        largo = ItemCatalogoPrecios(**datos_item_catalogo(catalogo, cod_prod_prov="x" * 51))
        assert "cod_prod_prov" in campos_con_error(largo)
        cincuenta = "tr-9/x " + "y" * 43
        assert len(cincuenta) == 50
        sin_errores(
            ItemCatalogoPrecios(
                **datos_item_catalogo(catalogo, cod_prod_prov=cincuenta, cod_producto="")
            )
        )

        # 3 y 4. Sin código del sistema, dos items, aunque repitan el nombre.
        for codigo in ("LT-02", "LT-03"):
            item = ItemCatalogoPrecios(
                **datos_item_catalogo(catalogo, cod_prod_prov=codigo, cod_producto="")
            )
            sin_errores(item)
            acepta_la_base(item)

        # 5. El código del proveedor no se repite en el catálogo.
        rechaza_la_validacion(ItemCatalogoPrecios(**datos_item_catalogo(catalogo, cod_producto="")))
        rechaza_la_base(ItemCatalogoPrecios(**datos_item_catalogo(catalogo, cod_producto="")))

        # 6. Un código del sistema (no vacío) tampoco.
        rechaza_la_base(ItemCatalogoPrecios(**datos_item_catalogo(catalogo, cod_prod_prov="LT-09")))

        # 7. En otro catálogo, los mismos códigos se aceptan.
        otro = CatalogoPrecios.objects.create(proveedor=lopez)
        acepta_la_base(ItemCatalogoPrecios(**datos_item_catalogo(otro)))
