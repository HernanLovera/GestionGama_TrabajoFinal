"""
Tests de los modelos del módulo de Inventario — Gestión Gama.

Verifican las reglas de negocio que viven en los modelos: el cálculo de
precios, la propagación entre paquete y fraccionado, y la determinación del
estado de stock.
"""

from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError

from apps.inventario.models import (
    CategoriaProducto,
    FormulaCalculo,
    ProductoEmpaquetado,
    ProductoFraccionado,
    formatear_decimal,
)

pytestmark = pytest.mark.django_db


# ############################################################################
# FÓRMULA DE CÁLCULO (CU-08, CU-09)
# ############################################################################


class TestFormulaCalculo:
    def test_obtener_devuelve_siempre_el_mismo_registro(self):
        """
        La fórmula es un singleton: no puede haber dos vigentes a la vez.

        Si obtener() creara un registro nuevo en cada llamada, dos partes del
        sistema podrían calcular precios con fórmulas distintas.
        """
        primera = FormulaCalculo.obtener()
        segunda = FormulaCalculo.obtener()

        assert primera.pk == segunda.pk == 1
        assert FormulaCalculo.objects.count() == 1

    def test_factor_combina_iva_y_ganancia(self, formula):
        """El factor es (100 + IVA + ganancia) / 100."""
        assert formula.factor == Decimal("2.24")

    def test_factor_refleja_los_valores_cargados(self, formula):
        """
        Un cambio en los porcentajes cambia el factor.

        Se usan valores distintos a los de la fixture para descartar que el
        factor esté fijo en 2,24.
        """
        formula.iva = 10
        formula.ganancia = 40

        assert formula.factor == Decimal("1.50")

    def test_calcular_precio_venta_aplica_el_factor(self, formula):
        """El precio de venta es el de compra multiplicado por el factor."""
        assert formula.calcular_precio_venta(Decimal("1000")) == Decimal("2240.00")

    def test_calcular_precio_venta_redondea_a_centavos(self, formula):
        """
        El resultado se redondea a dos decimales.

        333,33 x 2,24 da 746,6592: sin redondeo, el sistema arrastraría
        fracciones de centavo que ninguna caja registradora puede cobrar.
        """
        resultado = formula.calcular_precio_venta(Decimal("333.33"))

        assert resultado == Decimal("746.66")
        assert resultado.as_tuple().exponent == -2

    def test_calcular_precio_venta_sin_precio_de_compra(self, formula):
        """
        Un producto sin precio de compra no tiene precio de venta.

        Devolver cero en lugar de None haría aparecer productos gratis en el
        listado, que es peor que mostrar el dato como ausente.
        """
        assert formula.calcular_precio_venta(None) is None


class TestRecalculoDePrecios:
    def test_recalcular_actualiza_los_precios_existentes(self, formula, paquete):
        """
        Cambiar la fórmula debe reflejarse en todo el inventario (RF-06).

        Es el comportamiento central del CU-09: sin esto, los productos
        cargados antes del cambio seguirían con el precio viejo.
        """
        assert paquete.precio_venta == Decimal("2240.00")

        formula.ganancia = 3  # factor pasa a 1,24
        formula.save()
        formula.recalcular_todos_los_precios()

        paquete.refresh_from_db()
        assert paquete.precio_venta == Decimal("1240.00")

    def test_recalcular_devuelve_el_conteo_por_tipo(
        self, formula, paquete, paquete_fraccionable, fraccionado
    ):
        """
        El recálculo informa cuántos productos alcanzó.

        Es lo que el sistema muestra al usuario al terminar, así que el número
        debe corresponder a la realidad y no ser una estimación.
        """
        empaquetados, fraccionados = formula.recalcular_todos_los_precios()

        assert empaquetados == 2
        assert fraccionados == 1

    def test_recalcular_propaga_al_fraccionado(self, formula, paquete_fraccionable, fraccionado):
        """
        El precio del fraccionado también se actualiza.

        Su precio deriva del paquete, así que si el recálculo no lo alcanzara,
        quedaría desfasado hasta que alguien editara el paquete a mano.
        """
        formula.ganancia = 3  # factor 1,24 -> paquete a 1240, unidad a 12,40
        formula.save()
        formula.recalcular_todos_los_precios()

        fraccionado.refresh_from_db()
        assert fraccionado.precio_venta == Decimal("12.40")

    def test_recalculo_activo_es_falso_sin_proceso_en_curso(self, formula):
        """Sin recálculo iniciado, nada debe bloquearse."""
        assert formula.recalculo_activo is False

    def test_iniciar_y_finalizar_recalculo(self, formula, gerente):
        """
        El bloqueo se enciende y se apaga (CU-09).

        Es lo que impide que otro usuario opere con productos mientras los
        precios se están recalculando.
        """
        formula.iniciar_recalculo(gerente)
        formula.refresh_from_db()

        assert formula.recalculo_activo is True
        assert formula.recalculo_usuario_id == gerente.pk

        formula.finalizar_recalculo()
        formula.refresh_from_db()

        assert formula.recalculo_activo is False
        assert formula.recalculo_usuario_id is None

    def test_iniciar_recalculo_no_pisa_los_porcentajes(self, formula, gerente):
        """
        El bloqueo escribe solo sus propias columnas.

        Se usa update_fields justamente para eso: si escribiera el registro
        entero, un cambio hecho en paralelo quedaría revertido.
        """
        formula.iniciar_recalculo(gerente)

        # Se modifica el objeto en memoria SIN guardar y se vuelve a leer de la
        # base: los porcentajes deben conservar el valor original.
        formula.iva = 99
        recargada = FormulaCalculo.objects.get(pk=formula.pk)

        assert recargada.iva == 21


# ############################################################################
# ESTADO DE STOCK (RF-03)
# ############################################################################


class TestEstadoDeStock:
    """
    El estado se almacena en lugar de calcularse al vuelo, para poder filtrar
    por él en SQL. Eso hace imprescindible verificar que se recalcule en cada
    guardado: un estado desactualizado es peor que no tenerlo.
    """

    def test_stock_cero_es_sin_stock(self, paquete):
        paquete.cantidad_stock = 0
        paquete.save()

        assert paquete.estado == ProductoEmpaquetado.Estado.SIN_STOCK

    def test_stock_igual_al_umbral_es_bajo_stock(self, paquete):
        """
        El umbral marca el límite inferior de lo aceptable, así que estar
        justo en él ya es motivo de alerta.

        Es el caso borde donde un `<` en lugar de un `<=` pasaría inadvertido.
        """
        paquete.cantidad_stock = paquete.umbral_minimo
        paquete.save()

        assert paquete.estado == ProductoEmpaquetado.Estado.BAJO_STOCK

    def test_stock_uno_por_encima_del_umbral_es_ideal(self, paquete):
        """El otro lado del mismo borde."""
        paquete.cantidad_stock = paquete.umbral_minimo + 1
        paquete.save()

        assert paquete.estado == ProductoEmpaquetado.Estado.STOCK_IDEAL

    def test_cambiar_el_umbral_recalcula_el_estado(self, paquete):
        """
        Subir el umbral puede volver crítico un producto que no se movió.

        Es la razón por la que la vista del umbral llama a save() completo y no
        a un update_fields que dejaría el estado sin recalcular.
        """
        paquete.cantidad_stock = 50
        paquete.save()
        assert paquete.estado == ProductoEmpaquetado.Estado.STOCK_IDEAL

        paquete.umbral_minimo = 60
        paquete.save()

        assert paquete.estado == ProductoEmpaquetado.Estado.BAJO_STOCK

    def test_fraccionado_sin_umbral_solo_distingue_agotado(self, fraccionado):
        """
        El fraccionado no tiene umbral propio: sus unidades se reponen abriendo
        paquetes, no pidiéndolas al proveedor.

        Sin umbral, el estado solo puede ser agotado o disponible.
        """
        assert fraccionado.cantidad_stock == 0
        assert fraccionado.estado == ProductoFraccionado.Estado.SIN_STOCK

        fraccionado.cantidad_stock = Decimal("1")
        fraccionado.save()

        assert fraccionado.estado == ProductoFraccionado.Estado.STOCK_IDEAL


# ############################################################################
# PRODUCTO EMPAQUETADO (CU-01, CU-02)
# ############################################################################


class TestProductoEmpaquetado:
    def test_el_precio_de_venta_se_calcula_al_guardar(self, paquete):
        """
        El precio de venta no se carga a mano: lo deriva el sistema (CU-08).

        Es lo que garantiza que ningún producto quede con un margen distinto al
        que el negocio definió.
        """
        assert paquete.precio_venta == Decimal("2240.00")

    def test_cambiar_el_precio_de_compra_actualiza_el_de_venta(self, paquete):
        nuevo = Decimal("2500.00")
        paquete.precio_compra = nuevo
        paquete.save()

        assert paquete.precio_venta == Decimal("5600.00")

    def test_el_codigo_no_puede_repetirse(self, paquete, categoria):
        """
        Los códigos identifican productos de forma única.

        Al escanear un código de barras, el sistema debe encontrar exactamente
        un producto.
        """
        with pytest.raises(IntegrityError):
            ProductoEmpaquetado.objects.create(
                codigo=paquete.codigo,
                nombre="Otro producto",
                categoria=categoria,
                precio_compra=Decimal("500"),
                cantidad_por_paquete=Decimal("1"),
                cantidad_stock=1,
            )

    def test_unidades_por_paquete_en_texto(self, paquete_fraccionable):
        """El texto debe ser legible, sin ceros sobrantes ni exponentes."""
        assert paquete_fraccionable.unidades_por_paquete_texto == "100 unidades"

    def test_unidades_por_paquete_singular(self, paquete):
        """Un paquete de una unidad no dice "1 unidades"."""
        paquete.cantidad_por_paquete = Decimal("1")
        paquete.save()

        assert paquete.unidades_por_paquete_texto == "1 unidad"


# ############################################################################
# PRODUCTO FRACCIONADO (CU-04, CU-05)
# ############################################################################


class TestProductoFraccionado:
    def test_crear_desde_paquete_compone_el_nombre(self, paquete_fraccionable, fraccionado):
        """El nombre se deriva del paquete con el sufijo acordado."""
        assert fraccionado.nombre == "Caja de clavos 2 pulgadas - a granel"

    def test_nace_sin_stock(self, fraccionado):
        """
        No hay unidades sueltas hasta que alguien abra un paquete (CU-10).

        Nacer con stock inventaría mercadería que no existe en el almacén.
        """
        assert fraccionado.cantidad_stock == 0

    def test_hereda_los_atributos_del_paquete(self, paquete_fraccionable, fraccionado):
        """
        Un clavo suelto es el mismo producto que los de la caja.

        Si estos atributos pudieran diferir, el sistema mostraría el mismo
        producto con dos marcas distintas según cómo se venda.
        """
        for campo in ProductoFraccionado.CAMPOS_HEREDADOS:
            assert getattr(fraccionado, campo) == getattr(paquete_fraccionable, campo)

    def test_el_precio_deriva_del_paquete(self, paquete_fraccionable, fraccionado):
        """
        El precio unitario es el del paquete dividido por su contenido (RF-02).

        Se deriva del precio de VENTA del paquete y no de aplicar la fórmula al
        precio de compra unitario. Ambos caminos dan lo mismo en teoría, pero
        derivarlo garantiza que no puedan discrepar por redondeo.
        """
        assert paquete_fraccionable.precio_venta == Decimal("2240.00")
        assert fraccionado.precio_venta == Decimal("22.40")

    def test_modificar_el_paquete_propaga_al_fraccionado(self, paquete_fraccionable, fraccionado):
        """
        Los cambios en el paquete alcanzan a su fraccionado.

        Sin esta propagación, cambiar la marca de una caja dejaría al producto
        suelto con la marca vieja.
        """
        paquete_fraccionable.marca = "Tramontina"
        paquete_fraccionable.precio_compra = Decimal("2000.00")
        paquete_fraccionable.save()

        fraccionado.refresh_from_db()

        assert fraccionado.marca == "Tramontina"
        assert fraccionado.precio_venta == Decimal("44.80")

    def test_la_propagacion_no_toca_el_stock(self, paquete_fraccionable, fraccionado):
        """
        El stock del fraccionado es independiente del paquete.

        Son dos existencias distintas: paquetes cerrados por un lado, unidades
        sueltas por el otro. Propagar el stock las confundiría.
        """
        fraccionado.cantidad_stock = Decimal("250")
        fraccionado.save()

        paquete_fraccionable.precio_compra = Decimal("1500.00")
        paquete_fraccionable.save()

        fraccionado.refresh_from_db()
        assert fraccionado.cantidad_stock == Decimal("250")

    def test_un_paquete_no_puede_tener_dos_fraccionados(self, paquete_fraccionable, fraccionado):
        """
        La relación es uno a uno.

        Dos fraccionados del mismo paquete competirían por el mismo stock de
        origen al fraccionar.
        """
        with pytest.raises(IntegrityError):
            ProductoFraccionado.crear_desde_paquete(paquete_fraccionable, "FIJ-0002-G")

    def test_no_puede_derivar_de_un_paquete_no_fraccionable(self, paquete):
        """
        Solo los paquetes pensados para abrirse generan unidades sueltas.

        Un martillo o una llave no se fraccionan, y permitir el intento crearía
        un producto cuyo stock nunca podría reponerse.
        """
        candidato = ProductoFraccionado(
            codigo="FIJ-0001-F",
            nombre="Tornillo suelto",
            paquete_origen=paquete,
            cantidad_stock=0,
        )

        with pytest.raises(ValidationError):
            candidato.full_clean()

    def test_stock_texto_por_peso_conserva_decimales(self, paquete_fraccionable, fraccionado):
        """
        Medio kilo de clavos es un dato válido y debe mostrarse como tal.
        """
        paquete_fraccionable.medicion = "peso"
        paquete_fraccionable.save()

        fraccionado.refresh_from_db()
        fraccionado.cantidad_stock = Decimal("30.500")
        fraccionado.save()

        assert fraccionado.stock_texto == "30.5"

    def test_stock_texto_por_unidades_es_entero(self, fraccionado):
        """Medio tornillo no existe: el texto no debe sugerir lo contrario."""
        fraccionado.cantidad_stock = Decimal("340.000")
        fraccionado.save()

        assert fraccionado.stock_texto == "340"


# ############################################################################
# FORMATO DE NÚMEROS
# ############################################################################


class TestFormatearDecimal:
    """
    normalize() elimina los ceros sobrantes, pero también los enteros, y
    compensa con un exponente: 100,00 se convierte en 1E+2. Ese formato es
    correcto para un cálculo y desconcertante en pantalla.
    """

    @pytest.mark.parametrize(
        "entrada, esperado",
        [
            (Decimal("100.00"), "100"),
            (Decimal("1000.000"), "1000"),
            (Decimal("30.500"), "30.5"),
            (Decimal("0.250"), "0.25"),
            (Decimal("1750.000"), "1750"),
        ],
    )
    def test_nunca_devuelve_notacion_cientifica(self, entrada, esperado):
        resultado = formatear_decimal(entrada)

        assert resultado == esperado
        assert "E" not in resultado
        assert "e" not in resultado

    def test_valor_ausente_devuelve_cadena_vacia(self):
        assert formatear_decimal(None) == ""


# ############################################################################
# CATEGORÍAS
# ############################################################################


class TestCategoriaProducto:
    def test_el_nombre_no_puede_repetirse(self, categoria):
        with pytest.raises(IntegrityError):
            CategoriaProducto.objects.create(nombre=categoria.nombre)

    def test_productos_asignados_solo_cuenta_empaquetados_activos(
        self, categoria, paquete, paquete_fraccionable, fraccionado
    ):
        """
        El listado de bloqueo al eliminar una categoría muestra únicamente
        empaquetados.

        La categoría del fraccionado refleja la de su paquete y no se edita por
        separado, así que incluirlo duplicaría cada producto en la lista.
        """
        asignados = categoria.productos_asignados()

        assert paquete in asignados
        assert paquete_fraccionable in asignados
        assert fraccionado not in asignados

    def test_productos_asignados_ignora_los_dados_de_baja(self, categoria, paquete):
        """
        Un producto dado de baja no debe impedir eliminar su categoría: ya no
        forma parte de la operación.
        """
        paquete.activo = False
        paquete.save()

        assert paquete not in categoria.productos_asignados()
