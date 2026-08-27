"""
Tests de los formularios del módulo de Descuentos — Gestión Gama.

Verifican las validaciones que protegen la integridad de los datos antes de
llegar a la base: rangos de porcentaje, formato de las fechas sin año, límites
de stock en los lotes y filtrado de productos elegibles.
"""

import json
from datetime import date, timedelta

import pytest

from apps.descuentos.forms import (
    DescuentoExpiracionForm,
    DescuentoNormalForm,
    DescuentoPlazoForm,
    LotesForm,
    buscar_productos,
    buscar_productos_expirables,
    parsear_dia_mes,
    resolver_producto,
)
from apps.descuentos.models import DescuentoExpiracion, DescuentoNormal, Lote

pytestmark = pytest.mark.django_db


def fecha_futura(dias=10):
    """Devuelve una fecha ISO en el futuro, para los lotes de prueba."""
    return (date.today() + timedelta(days=dias)).isoformat()


# ############################################################################
# BÚSQUEDA Y RESOLUCIÓN DE PRODUCTOS
# ############################################################################


class TestBuscarProductos:
    def test_encuentra_por_nombre_parcial(self, producto):
        """
        Escribir parte del nombre debe encontrar el producto: es como se busca
        en un mostrador, sin recordar el nombre completo.
        """
        resultados = buscar_productos("martillo")

        assert len(resultados) == 1
        assert resultados[0]["identificador"] == f"empaquetado-{producto.pk}"

    def test_encuentra_por_codigo(self, producto):
        resultados = buscar_productos(producto.codigo)

        assert len(resultados) == 1

    def test_ignora_mayusculas(self, producto):
        assert len(buscar_productos("MARTILLO")) == 1

    def test_combina_ambos_tipos(self, paquete_fraccionable, fraccionado):
        """
        La búsqueda cubre empaquetados y fraccionados, que son modelos con
        tablas separadas.
        """
        resultados = buscar_productos("cal")
        tipos = {r["tipo"] for r in resultados}

        assert tipos == {"empaquetado", "fraccionado"}

    def test_ignora_los_dados_de_baja(self, producto):
        """Un producto retirado no debería recibir descuentos nuevos."""
        producto.activo = False
        producto.save()

        assert buscar_productos("martillo") == []

    def test_termino_vacio_no_devuelve_nada(self, producto):
        """
        Sin término de búsqueda no hay nada que sugerir: devolver el inventario
        entero sería inútil y costoso.
        """
        assert buscar_productos("") == []


class TestBuscarProductosExpirables:
    def test_solo_devuelve_los_que_expiran(self, producto, producto_expirable):
        """
        Sin fecha de vencimiento no hay nada que anticipar, así que esos
        productos no deben ni aparecer entre las opciones.
        """
        resultados = buscar_productos_expirables("00")
        identificadores = [r["identificador"] for r in resultados]

        assert f"empaquetado-{producto_expirable.pk}" in identificadores
        assert f"empaquetado-{producto.pk}" not in identificadores

    def test_excluye_los_que_ya_tienen_descuento(self, producto_expirable, descuento_expiracion):
        """
        Dos descuentos por expiración sobre el mismo producto superpondrían sus
        ventanas, y el sistema no tendría criterio para elegir cuál aplicar.

        Se filtra acá y no solo al validar para que el producto ni siquiera
        aparezca: descubrir que no se puede elegir recién al guardar sería una
        pérdida de tiempo evitable.
        """
        assert buscar_productos_expirables("cemento") == []

    def test_exige_al_menos_dos_caracteres(self, producto_expirable):
        """
        Con una sola letra las coincidencias son demasiadas para ser útiles: el
        usuario todavía no acotó nada.
        """
        assert buscar_productos_expirables("c") == []


class TestResolverProducto:
    def test_resuelve_un_empaquetado(self, producto):
        empaquetado, fraccionado = resolver_producto(f"empaquetado-{producto.pk}")

        assert empaquetado == producto
        assert fraccionado is None

    def test_resuelve_un_fraccionado(self, fraccionado):
        empaquetado, frac = resolver_producto(f"fraccionado-{fraccionado.pk}")

        assert empaquetado is None
        assert frac == fraccionado

    @pytest.mark.parametrize("identificador", ["", "invalido", "empaquetado-abc", "otro-1", "5"])
    def test_rechaza_identificadores_malformados(self, db, identificador):
        """
        El valor viaja en un campo oculto y puede alterarse antes de enviarse.
        """
        with pytest.raises(ValueError):
            resolver_producto(identificador)


# ############################################################################
# DESCUENTO NORMAL (RF-07)
# ############################################################################


class TestDescuentoNormalForm:
    def datos(self, producto, **cambios):
        base = {
            "nombre": "Promo de prueba",
            "porcentaje": "20",
            "producto": f"empaquetado-{producto.pk}",
        }
        return {**base, **cambios}

    def test_datos_completos_son_validos(self, producto):
        form = DescuentoNormalForm(self.datos(producto))

        assert form.is_valid(), form.errors

    @pytest.mark.parametrize("campo", ["nombre", "porcentaje", "producto"])
    def test_campos_obligatorios(self, producto, campo):
        datos = self.datos(producto)
        datos[campo] = ""

        form = DescuentoNormalForm(datos)

        assert not form.is_valid()
        assert campo in form.errors

    def test_rechaza_porcentaje_cero(self, producto):
        """Un descuento del 0% no descontaría nada."""
        form = DescuentoNormalForm(self.datos(producto, porcentaje="0"))

        assert not form.is_valid()
        assert "porcentaje" in form.errors

    def test_rechaza_porcentaje_cien(self, producto):
        """Un descuento del 100% regalaría el producto."""
        form = DescuentoNormalForm(self.datos(producto, porcentaje="100"))

        assert not form.is_valid()
        assert "porcentaje" in form.errors

    def test_acepta_los_extremos_validos(self, producto):
        """1 y 99 son los límites admitidos."""
        for valor in ("1", "99"):
            form = DescuentoNormalForm(self.datos(producto, porcentaje=valor))
            assert form.is_valid(), form.errors

    def test_recorta_espacios_del_nombre(self, producto):
        form = DescuentoNormalForm(self.datos(producto, nombre="  Promo  "))

        assert form.is_valid(), form.errors
        assert form.cleaned_data["nombre"] == "Promo"

    def test_rechaza_producto_inexistente(self, db):
        form = DescuentoNormalForm(
            {"nombre": "Promo", "porcentaje": "20", "producto": "empaquetado-9999"}
        )

        assert not form.is_valid()
        assert "producto" in form.errors

    def test_guarda_con_la_relacion_correcta(self, producto):
        form = DescuentoNormalForm(self.datos(producto))
        assert form.is_valid(), form.errors

        descuento = form.save()

        assert descuento.producto_empaquetado == producto
        assert descuento.producto_fraccionado is None

    def test_permite_dos_descuentos_sobre_el_mismo_producto(self, producto, descuento_normal):
        """
        Varios descuentos activos sobre lo mismo son válidos: al vender se
        aplica el mayor. Permitirlo deja que una promoción puntual conviva con
        una rebaja general sin desactivar la anterior.
        """
        form = DescuentoNormalForm(self.datos(producto, nombre="Otra promo"))

        assert form.is_valid(), form.errors


# ############################################################################
# DESCUENTO POR PLAZO (RF-08)
# ############################################################################


class TestParsearDiaMes:
    @pytest.mark.parametrize(
        "texto, esperado",
        [("15/06", (15, 6)), ("1/6", (1, 6)), ("15-06", (15, 6)), (" 31/12 ", (31, 12))],
    )
    def test_formatos_aceptados(self, texto, esperado):
        """
        Se admite el guion además de la barra porque es lo que sale de teclados
        numéricos sin barra.
        """
        assert parsear_dia_mes(texto, "inicio") == esperado

    @pytest.mark.parametrize("texto", ["", "15", "15/6/2026", "abc", "15//6"])
    def test_formatos_rechazados(self, texto):
        from django.core.exceptions import ValidationError

        with pytest.raises(ValidationError):
            parsear_dia_mes(texto, "inicio")

    def test_rechaza_fechas_inexistentes(self):
        """
        El 31 de febrero pasa cualquier validación de rango por separado y no
        existe en ningún calendario.
        """
        from django.core.exceptions import ValidationError

        with pytest.raises(ValidationError):
            parsear_dia_mes("31/02", "inicio")

    def test_acepta_el_29_de_febrero(self):
        """
        Se valida contra un año bisiesto: en esos años el plazo debe aplicarse.
        """
        assert parsear_dia_mes("29/02", "inicio") == (29, 2)


class TestDescuentoPlazoForm:
    def datos(self, **cambios):
        base = {
            "nombre": "Liquidacion de prueba",
            "porcentaje": "15",
            "fecha_inicio": "01/06",
            "fecha_fin": "31/08",
            "productos": "",
        }
        return {**base, **cambios}

    def test_datos_completos_son_validos(self, db):
        form = DescuentoPlazoForm(self.datos())

        assert form.is_valid(), form.errors

    def test_guarda_las_dos_fechas_por_separado(self, db):
        """
        Es el caso que falló en su momento: las fechas se asignan en save() y
        no en los clean_*, porque ModelForm reconstruye la instancia después de
        validar y descartaría lo escrito antes.
        """
        form = DescuentoPlazoForm(self.datos())
        assert form.is_valid(), form.errors

        descuento = form.save()

        assert (descuento.dia_inicio, descuento.mes_inicio) == (1, 6)
        assert (descuento.dia_fin, descuento.mes_fin) == (31, 8)

    def test_admite_un_rango_que_cruza_el_anio(self, db):
        """Diciembre a febrero: la temporada de verano."""
        form = DescuentoPlazoForm(self.datos(fecha_inicio="01/12", fecha_fin="28/02"))
        assert form.is_valid(), form.errors

        descuento = form.save()

        assert descuento.cruza_anio is True

    def test_guarda_los_productos_de_ambos_tipos(self, producto, fraccionado):
        identificadores = f"empaquetado-{producto.pk},fraccionado-{fraccionado.pk}"
        form = DescuentoPlazoForm(self.datos(productos=identificadores))
        assert form.is_valid(), form.errors

        descuento = form.save()

        assert descuento.productos_empaquetados.count() == 1
        assert descuento.productos_fraccionados.count() == 1

    def test_descarta_identificadores_repetidos(self, producto):
        """
        El selector ya impide agregar el mismo producto dos veces, así que un
        duplicado solo puede llegar de un envío manipulado. Descartarlo produce
        el mismo resultado que el usuario esperaba.
        """
        repetido = f"empaquetado-{producto.pk},empaquetado-{producto.pk}"
        form = DescuentoPlazoForm(self.datos(productos=repetido))
        assert form.is_valid(), form.errors

        descuento = form.save()

        assert descuento.productos_empaquetados.count() == 1

    def test_lista_de_productos_vacia_es_valida(self, db):
        """
        Permite dejar preparada la estructura del descuento y asignarle los
        productos más adelante.
        """
        form = DescuentoPlazoForm(self.datos(productos=""))

        assert form.is_valid(), form.errors

    def test_rechaza_un_producto_inexistente(self, db):
        form = DescuentoPlazoForm(self.datos(productos="empaquetado-9999"))

        assert not form.is_valid()
        assert "productos" in form.errors

    @pytest.mark.parametrize("campo", ["nombre", "porcentaje", "fecha_inicio", "fecha_fin"])
    def test_campos_obligatorios(self, db, campo):
        datos = self.datos()
        datos[campo] = ""

        form = DescuentoPlazoForm(datos)

        assert not form.is_valid()
        assert campo in form.errors


# ############################################################################
# DESCUENTO POR EXPIRACIÓN (RF-09)
# ############################################################################


class TestDescuentoExpiracionForm:
    def datos(self, producto, **cambios):
        base = {
            "nombre": "Cemento por vencer",
            "porcentaje": "20",
            "dias_anticipacion": "30",
            "producto": f"empaquetado-{producto.pk}",
            "lotes": "",
        }
        return {**base, **cambios}

    def test_datos_completos_son_validos(self, producto_expirable):
        form = DescuentoExpiracionForm(self.datos(producto_expirable))

        assert form.is_valid(), form.errors

    def test_rechaza_productos_que_no_expiran(self, producto):
        """Sin fecha de vencimiento no hay nada que anticipar."""
        form = DescuentoExpiracionForm(self.datos(producto))

        assert not form.is_valid()
        assert "producto" in form.errors

    def test_rechaza_un_producto_con_descuento_previo(
        self, producto_expirable, descuento_expiracion
    ):
        form = DescuentoExpiracionForm(self.datos(producto_expirable))

        assert not form.is_valid()
        assert "producto" in form.errors

    def test_rechaza_anticipacion_cero(self, producto_expirable):
        """Menos de un día no daría margen para vender nada."""
        form = DescuentoExpiracionForm(self.datos(producto_expirable, dias_anticipacion="0"))

        assert not form.is_valid()
        assert "dias_anticipacion" in form.errors

    def test_rechaza_anticipacion_mayor_a_un_anio(self, producto_expirable):
        """
        Una ventana de más de un año equivale a una rebaja permanente, que
        correspondería a un descuento normal.
        """
        form = DescuentoExpiracionForm(self.datos(producto_expirable, dias_anticipacion="400"))

        assert not form.is_valid()
        assert "dias_anticipacion" in form.errors

    def test_sin_lotes_es_valido(self, producto_expirable):
        """
        Permite dejar el descuento preparado antes de recibir la mercadería. Lo
        que no puede es aplicarse, y de eso se encarga el modelo.
        """
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes=""))
        assert form.is_valid(), form.errors

        descuento = form.save()

        assert descuento.activo is False

    def test_guarda_los_lotes_cargados(self, producto_expirable):
        lotes = json.dumps(
            [
                {"fecha": fecha_futura(10), "cantidad": 5},
                {"fecha": fecha_futura(40), "cantidad": 8},
            ]
        )
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes=lotes))
        assert form.is_valid(), form.errors

        descuento = form.save()

        assert descuento.lotes.count() == 2
        assert descuento.activo is True

    def test_rechaza_lotes_con_fecha_pasada(self, producto_expirable):
        lotes = json.dumps(
            [{"fecha": (date.today() - timedelta(days=1)).isoformat(), "cantidad": 5}]
        )
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes=lotes))

        assert not form.is_valid()
        assert "lotes" in form.errors

    def test_rechaza_un_lote_que_vence_hoy(self, producto_expirable):
        """
        El descuento existe para dar margen de venta, y ese margen ya se agotó.
        """
        lotes = json.dumps([{"fecha": date.today().isoformat(), "cantidad": 5}])
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes=lotes))

        assert not form.is_valid()
        assert "lotes" in form.errors

    def test_rechaza_dos_lotes_con_la_misma_fecha(self, producto_expirable):
        """
        Representarían la misma partida cargada dos veces. Sumarlos en uno solo
        es más claro que dejar dos filas idénticas.
        """
        misma = fecha_futura(15)
        lotes = json.dumps([{"fecha": misma, "cantidad": 3}, {"fecha": misma, "cantidad": 4}])
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes=lotes))

        assert not form.is_valid()
        assert "lotes" in form.errors

    def test_rechaza_cantidad_cero(self, producto_expirable):
        lotes = json.dumps([{"fecha": fecha_futura(), "cantidad": 0}])
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes=lotes))

        assert not form.is_valid()

    def test_rechaza_json_malformado(self, producto_expirable):
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes="{no es json}"))

        assert not form.is_valid()
        assert "lotes" in form.errors

    def test_los_lotes_no_pueden_superar_el_stock(self, producto_expirable):
        """
        Cada lote representa mercadería física del almacén. Sin este límite, el
        sistema podría afirmar que hay cuarenta unidades por vencer cuando en el
        estante quedan treinta.
        """
        assert producto_expirable.cantidad_stock == 30

        lotes = json.dumps(
            [
                {"fecha": fecha_futura(10), "cantidad": 20},
                {"fecha": fecha_futura(20), "cantidad": 20},
            ]
        )
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes=lotes))

        assert not form.is_valid()
        assert "lotes" in form.errors

    def test_los_lotes_pueden_igualar_el_stock(self, producto_expirable):
        """
        Asignar todo el stock a lotes es válido: es el caso de una mercadería
        que vence entera. Es el borde donde un `>=` rechazaría una operación
        legítima.
        """
        lotes = json.dumps(
            [
                {"fecha": fecha_futura(10), "cantidad": 20},
                {"fecha": fecha_futura(20), "cantidad": 10},
            ]
        )
        form = DescuentoExpiracionForm(self.datos(producto_expirable, lotes=lotes))

        assert form.is_valid(), form.errors


# ############################################################################
# GESTIÓN DE LOTES
# ############################################################################


class TestLotesForm:
    def test_precarga_los_lotes_actuales(self, descuento_expiracion, lote):
        """
        Sin la precarga, el usuario abriría la pantalla vacía y tendría que
        rearmar los lotes que ya existen.
        """
        form = LotesForm(descuento=descuento_expiracion)

        cargados = json.loads(form.fields["lotes"].initial)

        assert len(cargados) == 1
        assert cargados[0]["cantidad"] == 10

    def test_reemplaza_la_lista_entera(self, descuento_expiracion, lote):
        """
        Lo que el usuario ve en pantalla es la lista definitiva, así que un lote
        que quitó debe desaparecer y no quedar porque ya estaba.
        """
        nuevos = json.dumps([{"fecha": fecha_futura(50), "cantidad": 7}])
        form = LotesForm({"lotes": nuevos}, descuento=descuento_expiracion)
        assert form.is_valid(), form.errors

        form.guardar()

        assert descuento_expiracion.lotes.count() == 1
        assert descuento_expiracion.lotes.first().cantidad == 7

    def test_lista_vacia_deja_el_descuento_inactivo(self, descuento_expiracion, lote):
        """
        Quitar todos los lotes es válido y equivale a desactivar el descuento:
        sin fechas de vencimiento no hay nada contra lo cual comparar.
        """
        form = LotesForm({"lotes": ""}, descuento=descuento_expiracion)
        assert form.is_valid(), form.errors

        form.guardar()

        assert descuento_expiracion.lotes.count() == 0
        assert descuento_expiracion.activo is False

    def test_respeta_el_limite_de_stock(self, descuento_expiracion):
        """El producto tiene 30 unidades."""
        lotes = json.dumps([{"fecha": fecha_futura(10), "cantidad": 31}])
        form = LotesForm({"lotes": lotes}, descuento=descuento_expiracion)

        assert not form.is_valid()
        assert "lotes" in form.errors

    def test_quitar_un_lote_libera_su_cupo(self, descuento_expiracion):
        """
        Al reemplazar la lista, las unidades del lote viejo dejan de contar. Sin
        eso, cargar treinta después de haber tenido treinta sería rechazado por
        sumar sesenta.
        """
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() + timedelta(days=10),
            cantidad=30,
        )

        reemplazo = json.dumps([{"fecha": fecha_futura(20), "cantidad": 30}])
        form = LotesForm({"lotes": reemplazo}, descuento=descuento_expiracion)

        assert form.is_valid(), form.errors
