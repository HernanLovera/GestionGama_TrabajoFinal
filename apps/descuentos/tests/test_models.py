"""
Tests de los modelos del módulo de Descuentos — Gestión Gama.

Verifican las reglas de negocio que viven en los modelos: el cálculo de precios
rebajados, la vigencia de los plazos, el estado derivado de los descuentos por
expiración y el consumo de lotes al vender.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.descuentos.models import (
    DescuentoExpiracion,
    DescuentoNormal,
    DescuentoPlazo,
    Lote,
)

pytestmark = pytest.mark.django_db


# ############################################################################
# DESCUENTO NORMAL (RF-07)
# ############################################################################


class TestDescuentoNormal:
    def test_precio_rebajado_aplica_el_porcentaje(self, descuento_normal):
        """
        El precio final es el de venta menos el porcentaje.

        2240 con 25% de descuento da 1680: un número exacto que no depende del
        redondeo, para que el test falle solo si el cálculo está mal.
        """
        assert descuento_normal.precio_venta == Decimal("2240.00")
        assert descuento_normal.precio_rebajado == Decimal("1680.00")

    def test_el_precio_rebajado_sigue_al_del_producto(self, descuento_normal, producto):
        """
        No se guarda en una columna: se deriva del producto cada vez.

        Es lo que impide que el descuento quede mostrando una oferta vieja
        cuando cambia el precio de venta, algo que ocurre en cada modificación
        de la fórmula de cálculo (RF-06).
        """
        producto.precio_compra = Decimal("2000.00")
        producto.save()

        descuento_normal.refresh_from_db()

        assert descuento_normal.precio_venta == Decimal("4480.00")
        assert descuento_normal.precio_rebajado == Decimal("3360.00")

    def test_el_ahorro_es_la_diferencia(self, descuento_normal):
        assert descuento_normal.ahorro == Decimal("560.00")

    def test_producto_unifica_las_dos_relaciones(self, descuento_normal, producto, fraccionado):
        """
        La propiedad devuelve el producto sea del tipo que sea.

        Sin ella, cada vista y cada template tendrían que preguntar cuál de las
        dos relaciones está cargada.
        """
        assert descuento_normal.producto == producto

        sobre_fraccionado = DescuentoNormal.objects.create(
            nombre="Promo cal suelta",
            porcentaje=10,
            producto_fraccionado=fraccionado,
        )

        assert sobre_fraccionado.producto == fraccionado
        assert sobre_fraccionado.tipo_producto == "fraccionado"

    def test_no_puede_tener_dos_productos(self, producto, fraccionado):
        """
        Con ambos cargados el descuento sería ambiguo.

        La restricción está en la base de datos, así que también protege los
        datos cargados desde el admin o desde un script.
        """
        with pytest.raises(IntegrityError):
            DescuentoNormal.objects.create(
                nombre="Invalido",
                porcentaje=10,
                producto_empaquetado=producto,
                producto_fraccionado=fraccionado,
            )

    def test_no_puede_quedarse_sin_producto(self, db):
        """Sin producto, el descuento no se aplicaría a nada."""
        with pytest.raises(IntegrityError):
            DescuentoNormal.objects.create(nombre="Invalido", porcentaje=10)

    def test_mejor_para_devuelve_el_mayor(self, producto):
        """
        Con varios descuentos activos sobre lo mismo se aplica el mayor.

        Es lo que el cliente espera al ver dos ofertas anunciadas, y evita que
        el orden de carga determine cuál termina cobrándose.
        """
        DescuentoNormal.objects.create(nombre="Chico", porcentaje=10, producto_empaquetado=producto)
        grande = DescuentoNormal.objects.create(
            nombre="Grande", porcentaje=30, producto_empaquetado=producto
        )
        DescuentoNormal.objects.create(
            nombre="Mediano", porcentaje=20, producto_empaquetado=producto
        )

        assert DescuentoNormal.mejor_para(producto, "empaquetado") == grande

    def test_mejor_para_ignora_los_inactivos(self, producto):
        """
        Un descuento desactivado deja de aplicarse de inmediato, sin necesidad
        de eliminarlo.
        """
        DescuentoNormal.objects.create(
            nombre="Grande pero apagado",
            porcentaje=50,
            producto_empaquetado=producto,
            activo=False,
        )
        vigente = DescuentoNormal.objects.create(
            nombre="Chico activo", porcentaje=10, producto_empaquetado=producto
        )

        assert DescuentoNormal.mejor_para(producto, "empaquetado") == vigente

    def test_mejor_para_sin_descuentos(self, producto):
        """Devuelve None en lugar de fallar: la mayoría de los productos no tiene."""
        assert DescuentoNormal.mejor_para(producto, "empaquetado") is None


# ############################################################################
# DESCUENTO POR PLAZO (RF-08)
# ############################################################################


class TestDescuentoPlazo:
    def test_fechas_en_texto(self, descuento_plazo):
        """Se muestran con dos dígitos, sin año: el plazo se repite cada temporada."""
        assert descuento_plazo.desde_texto == "01/06"
        assert descuento_plazo.hasta_texto == "31/08"

    def test_vigente_dentro_del_rango(self, descuento_plazo):
        """Julio cae entre junio y agosto."""
        assert descuento_plazo.esta_vigente(date(2026, 7, 15)) is True

    def test_no_vigente_fuera_del_rango(self, descuento_plazo):
        assert descuento_plazo.esta_vigente(date(2026, 10, 1)) is False

    def test_el_primer_dia_esta_incluido(self, descuento_plazo):
        """
        El rango incluye ambos extremos.

        Es el borde donde un `<` en lugar de un `<=` dejaría el descuento sin
        aplicarse justo el día que empieza.
        """
        assert descuento_plazo.esta_vigente(date(2026, 6, 1)) is True

    def test_el_ultimo_dia_esta_incluido(self, descuento_plazo):
        assert descuento_plazo.esta_vigente(date(2026, 8, 31)) is True

    def test_el_dia_previo_queda_fuera(self, descuento_plazo):
        assert descuento_plazo.esta_vigente(date(2026, 5, 31)) is False

    def test_el_dia_siguiente_queda_fuera(self, descuento_plazo):
        assert descuento_plazo.esta_vigente(date(2026, 9, 1)) is False


class TestPlazoQueCruzaElAnio:
    """
    Un plazo de diciembre a febrero es válido y habitual —la temporada de
    verano—, pero su inicio es posterior a su fin en el calendario.

    Sin contemplarlo, la comparación simple daría siempre falso y ese descuento
    nunca figuraría vigente.
    """

    @pytest.fixture
    def verano(self, db):
        return DescuentoPlazo.objects.create(
            nombre="Temporada de verano",
            porcentaje=10,
            dia_inicio=1,
            mes_inicio=12,
            dia_fin=28,
            mes_fin=2,
        )

    def test_se_detecta_el_cruce(self, verano):
        assert verano.cruza_anio is True

    def test_vigente_en_diciembre(self, verano):
        assert verano.esta_vigente(date(2026, 12, 15)) is True

    def test_vigente_en_enero(self, verano):
        """El mes que está del otro lado del cambio de año."""
        assert verano.esta_vigente(date(2027, 1, 20)) is True

    def test_vigente_en_febrero(self, verano):
        assert verano.esta_vigente(date(2027, 2, 28)) is True

    def test_no_vigente_en_junio(self, verano):
        assert verano.esta_vigente(date(2026, 6, 15)) is False

    def test_no_vigente_el_dia_despues_del_fin(self, verano):
        assert verano.esta_vigente(date(2027, 3, 1)) is False


class TestPlazoProductos:
    def test_cuenta_los_productos_de_ambos_tipos(self, descuento_plazo, fraccionado):
        """
        El plazo alcanza empaquetados y fraccionados a la vez, que son modelos
        con tablas separadas.
        """
        descuento_plazo.productos_fraccionados.add(fraccionado)

        assert descuento_plazo.cantidad_productos == 2

    def test_productos_combina_y_ordena(self, descuento_plazo, producto, fraccionado):
        """
        Se ordenan por nombre para que el listado se lea de corrido, sin que los
        empaquetados queden todos antes que los fraccionados.
        """
        descuento_plazo.productos_fraccionados.add(fraccionado)

        nombres = [p.nombre for p in descuento_plazo.productos]

        assert nombres == sorted(nombres, key=str.lower)
        assert len(nombres) == 2

    def test_precio_rebajado_por_producto(self, descuento_plazo, producto):
        """15% sobre 2240 da 1904."""
        assert descuento_plazo.precio_rebajado(producto) == Decimal("1904.00")

    def test_un_plazo_puede_no_tener_productos(self, db):
        """
        Es válido: permite dejar preparada la estructura del descuento y
        asignarle los productos más adelante.
        """
        vacio = DescuentoPlazo.objects.create(
            nombre="Sin productos aun",
            porcentaje=20,
            dia_inicio=1,
            mes_inicio=1,
            dia_fin=31,
            mes_fin=1,
        )

        assert vacio.cantidad_productos == 0
        assert vacio.productos == []

    def test_rechaza_una_fecha_inexistente(self, db):
        """
        El 31 de febrero pasa los validadores de rango por separado —día entre
        1 y 31, mes entre 1 y 12— y no existe en ningún calendario.
        """
        invalido = DescuentoPlazo(
            nombre="Fecha imposible",
            porcentaje=10,
            dia_inicio=31,
            mes_inicio=2,
            dia_fin=1,
            mes_fin=3,
        )

        with pytest.raises(ValidationError):
            invalido.full_clean()

    def test_acepta_el_29_de_febrero(self, db):
        """
        Se valida contra un año bisiesto: en esos años el plazo debe aplicarse.
        """
        bisiesto = DescuentoPlazo(
            nombre="Fin de febrero",
            porcentaje=10,
            dia_inicio=1,
            mes_inicio=2,
            dia_fin=29,
            mes_fin=2,
        )

        bisiesto.full_clean()  # No debe lanzar.


# ############################################################################
# DESCUENTO POR EXPIRACIÓN (RF-09)
# ############################################################################


class TestDescuentoExpiracion:
    def test_sin_lotes_esta_inactivo(self, descuento_expiracion):
        """
        Sin lotes no hay ninguna fecha de vencimiento contra la cual comparar,
        así que el descuento no puede dispararse.
        """
        assert descuento_expiracion.activo is False
        assert descuento_expiracion.se_esta_aplicando is False

    def test_con_lotes_esta_activo(self, descuento_expiracion, lote):
        """
        Cargar un lote ya expresa la intención de que el descuento rija: no hay
        una bandera aparte que activar.
        """
        assert descuento_expiracion.activo is True

    def test_se_aplica_si_un_lote_entro_en_la_ventana(self, descuento_expiracion, lote):
        """El lote vence en diez días y la ventana es de treinta."""
        assert descuento_expiracion.se_esta_aplicando is True

    def test_no_se_aplica_si_falta_mucho(self, descuento_expiracion):
        """Un lote lejano no dispara nada: todavía hay tiempo de venderlo."""
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() + timedelta(days=200),
            cantidad=5,
        )

        assert descuento_expiracion.activo is True
        assert descuento_expiracion.se_esta_aplicando is False

    def test_precio_rebajado(self, descuento_expiracion):
        """20% sobre 2240 da 1792."""
        assert descuento_expiracion.precio_rebajado == Decimal("1792.00")

    def test_un_producto_no_puede_tener_dos(self, producto_expirable):
        """
        Sus ventanas de anticipación se superpondrían y el sistema no tendría
        criterio para elegir cuál aplicar.
        """
        DescuentoExpiracion.objects.create(
            nombre="Primero",
            porcentaje=10,
            dias_anticipacion=15,
            producto_empaquetado=producto_expirable,
        )

        with pytest.raises(IntegrityError):
            DescuentoExpiracion.objects.create(
                nombre="Segundo",
                porcentaje=20,
                dias_anticipacion=30,
                producto_empaquetado=producto_expirable,
            )

    def test_rechaza_productos_que_no_expiran(self, producto):
        """Sin fecha de vencimiento no hay nada que anticipar."""
        invalido = DescuentoExpiracion(
            nombre="Sobre algo que no vence",
            porcentaje=10,
            dias_anticipacion=30,
            producto_empaquetado=producto,
        )

        with pytest.raises(ValidationError):
            invalido.full_clean()

    def test_unidades_sin_lote_es_el_margen_disponible(self, descuento_expiracion, lote):
        """
        Cada lote representa mercadería física, así que la suma no puede
        superar el stock. El producto tiene 30 y el lote ocupa 10.
        """
        assert descuento_expiracion.unidades_en_lotes == 10
        assert descuento_expiracion.unidades_sin_lote == 20

    def test_el_margen_nunca_es_negativo(self, descuento_expiracion):
        """
        Si el stock bajara por debajo de lo ya asignado, el margen se informa
        como cero y no como un número negativo, que no significaría nada.
        """
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() + timedelta(days=5),
            cantidad=30,
        )

        producto = descuento_expiracion.producto
        producto.cantidad_stock = 10
        producto.save()

        assert descuento_expiracion.unidades_sin_lote == 0


class TestConsumoDeLotes:
    """
    Al vender, el stock de los lotes debe bajar con el del producto: son la
    misma mercadería contada de otra manera.
    """

    @pytest.fixture
    def con_tres_lotes(self, descuento_expiracion):
        """
        Tres lotes con vencimientos escalonados, cargados en desorden.

        El desorden es deliberado: verifica que el consumo respete la fecha y
        no el orden de creación.
        """
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() + timedelta(days=60),
            cantidad=10,
        )
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() + timedelta(days=10),
            cantidad=5,
        )
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() + timedelta(days=30),
            cantidad=8,
        )
        return descuento_expiracion

    def test_consume_del_mas_proximo_a_vencer(self, con_tres_lotes):
        """
        Es el criterio de rotación habitual en cualquier depósito: vender lo
        viejo y conservar lo nuevo. Al revés, la mercadería próxima a vencer
        quedaría sin salida.
        """
        sobrante = con_tres_lotes.consumir(3)

        assert sobrante == 0

        primero = con_tres_lotes.lotes.first()
        assert primero.dias_restantes == 10
        assert primero.cantidad == 2

    def test_un_lote_agotado_se_elimina(self, con_tres_lotes):
        """Un lote en cero ya no representa nada."""
        con_tres_lotes.consumir(5)

        assert con_tres_lotes.lotes.count() == 2
        assert con_tres_lotes.lotes.first().dias_restantes == 30

    def test_el_consumo_atraviesa_varios_lotes(self, con_tres_lotes):
        """
        Una venta grande agota el primero y sigue con el siguiente, en lugar de
        detenerse al vaciar uno.
        """
        sobrante = con_tres_lotes.consumir(9)

        assert sobrante == 0
        assert con_tres_lotes.lotes.count() == 2

        # Quedan 4 del lote de 30 días y los 10 del de 60.
        restante = con_tres_lotes.lotes.first()
        assert restante.dias_restantes == 30
        assert restante.cantidad == 4

    def test_informa_lo_que_no_pudo_descontar(self, con_tres_lotes):
        """
        Un sobrante mayor a cero señala que el stock del producto y el de sus
        lotes están desalineados, algo que puede ocurrir si se cargó mercadería
        sin registrarla en un lote.
        """
        sobrante = con_tres_lotes.consumir(50)

        assert sobrante == 27  # 50 pedidas, 23 disponibles
        assert con_tres_lotes.lotes.count() == 0

    def test_consumir_cero_no_altera_nada(self, con_tres_lotes):
        con_tres_lotes.consumir(0)

        assert con_tres_lotes.lotes.count() == 3


class TestLimpiezaDeVencidos:
    def test_elimina_los_vencidos(self, descuento_expiracion):
        """
        Un lote vencido no representa mercadería vendible: esa partida debería
        haberse retirado del estante.
        """
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() - timedelta(days=1),
            cantidad=5,
        )
        vigente = Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() + timedelta(days=10),
            cantidad=8,
        )

        eliminados = descuento_expiracion.limpiar_lotes_vencidos()

        assert eliminados == 1
        assert list(descuento_expiracion.lotes.all()) == [vigente]

    def test_conserva_el_que_vence_hoy(self, descuento_expiracion):
        """
        Solo se eliminan los anteriores a hoy. El que vence hoy todavía está en
        su último día de vida útil, así que la mercadería sigue siendo vendible.
        """
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today(),
            cantidad=5,
        )

        assert descuento_expiracion.limpiar_lotes_vencidos() == 0

    def test_limpieza_global(self, descuento_expiracion, paquete_fraccionable):
        """
        Se resuelve con una única consulta en lugar de recorrer los descuentos
        uno por uno.
        """
        otro = DescuentoExpiracion.objects.create(
            nombre="Otro",
            porcentaje=10,
            dias_anticipacion=15,
            producto_empaquetado=paquete_fraccionable,
        )

        for descuento in (descuento_expiracion, otro):
            Lote.objects.create(
                descuento=descuento,
                fecha_expiracion=date.today() - timedelta(days=3),
                cantidad=4,
            )

        assert DescuentoExpiracion.limpiar_vencidos_de_todos() == 2
        assert Lote.objects.count() == 0


class TestLote:
    def test_dias_restantes(self, lote):
        assert lote.dias_restantes == 10

    def test_dias_restantes_negativo_si_vencio(self, descuento_expiracion):
        """
        El valor negativo es información útil: distingue un lote por vencer de
        uno que debería haberse retirado.
        """
        vencido = Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() - timedelta(days=5),
            cantidad=3,
        )

        assert vencido.dias_restantes == -5
        assert vencido.vencido is True

    def test_en_ventana_dentro_del_plazo(self, lote):
        assert lote.en_ventana(30) is True

    def test_en_ventana_justo_en_el_limite(self, lote):
        """
        Faltan diez días y la ventana es de diez: el borde debe estar incluido.

        Es donde un `<` en lugar de un `<=` dejaría el descuento sin activarse
        justo el día que corresponde.
        """
        assert lote.en_ventana(10) is True

    def test_fuera_de_ventana_si_falta_mas(self, lote):
        assert lote.en_ventana(9) is False

    def test_un_lote_vencido_nunca_esta_en_ventana(self, descuento_expiracion):
        """Esa mercadería ya no debería venderse, ni siquiera rebajada."""
        vencido = Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() - timedelta(days=1),
            cantidad=3,
        )

        assert vencido.en_ventana(365) is False

    def test_rechaza_una_fecha_pasada(self, descuento_expiracion):
        candidato = Lote(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() - timedelta(days=1),
            cantidad=5,
        )

        with pytest.raises(ValidationError):
            candidato.full_clean()

    def test_rechaza_la_fecha_de_hoy(self, descuento_expiracion):
        """
        Un lote que vence hoy tampoco sirve: el descuento existe para dar margen
        de venta, y ese margen ya se agotó.
        """
        candidato = Lote(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today(),
            cantidad=5,
        )

        with pytest.raises(ValidationError):
            candidato.full_clean()

    def test_se_ordenan_por_vencimiento(self, descuento_expiracion):
        """Lo que primero se pierde es lo primero que hay que mirar."""
        for dias in (50, 10, 30):
            Lote.objects.create(
                descuento=descuento_expiracion,
                fecha_expiracion=date.today() + timedelta(days=dias),
                cantidad=2,
            )

        restantes = [lote.dias_restantes for lote in descuento_expiracion.lotes.all()]

        assert restantes == [10, 30, 50]

    def test_eliminar_el_descuento_arrastra_los_lotes(self, descuento_expiracion, lote):
        """Un lote no significa nada fuera del descuento que lo agrupa."""
        descuento_expiracion.delete()

        assert Lote.objects.count() == 0
