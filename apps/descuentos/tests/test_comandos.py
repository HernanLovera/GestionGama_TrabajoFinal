"""
Pruebas de los comandos que cargan datos de ejemplo para el desarrollo —
Gestión Gama.

Pruebas de integración: ejecutan los comandos sobre la base de prueba y
verifican que los datos queden válidos, con los casos que hacen falta para
revisar las pantallas a mano.

Fuentes: RNF-04, RNF-05 y las decisiones del autor D-141, D-169, D-213, D-236,
D-269, D-280 y D-281.
"""

from io import StringIO

import pytest
from django.core.management import call_command
from django.utils import timezone

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Descuento, Lote
from apps.inventario.management.commands.poblar_inventario import CATALOGO
from apps.inventario.models import Producto

# Los productos del catálogo que vencen (D-280): pinturas y aglomerantes.
EXPIRABLES = {
    "Latex interior",
    "Esmalte sintetico",
    "Barniz marino",
    "Diluyente",
    "Bolsa de cemento",
    "Bolsa de cal",
}


def ejecutar(comando, *argumentos):
    call_command(comando, *argumentos, stdout=StringIO())


@pytest.fixture
def poblado(db):
    """El inventario y los descuentos de ejemplo, como se cargan en desarrollo."""
    ejecutar("poblar_inventario")
    ejecutar("poblar_descuentos")


# ############################################################################
# 22. DATOS DE EJEMPLO — D-280, D-281
# ############################################################################


class TestDatosDeEjemplo:
    def test_poblar_inventario_marca_los_expirables_y_algunos_dados_de_baja(self, db):
        """[CP-532]"""
        # Se crean todas las combinaciones del catálogo (producto y tamaño), para
        # comprobar la marca de cada línea.
        ejecutar("poblar_inventario", "--cantidad", str(sum(len(e[3]) for e in CATALOGO)))

        productos = list(Producto.objects.all())
        for base in EXPIRABLES:
            assert any(p.nombre.startswith(base) for p in productos), base
        for producto in productos:
            esperado = any(producto.nombre.startswith(base) for base in EXPIRABLES)
            assert producto.es_expirable is esperado, producto.nombre
        assert 2 <= sum(p.baja for p in productos) <= 3

    def test_poblar_descuentos_por_plazo(self, poblado):
        """[CP-533]"""
        plazos = list(DescPorPlazo.objects.all())

        assert len(plazos) == 6
        for plazo in plazos:
            plazo.full_clean()  # todos válidos
            assert plazo.productos.exists()
        assert any(p.estado_desc == Descuento.EstadoDescuento.INACTIVO for p in plazos)
        # Uno cruza el fin de año.
        assert any(
            (p.mes_inicio, p.dia_inicio) > (p.mes_finalizacion, p.dia_finalizacion) for p in plazos
        )
        # Alguno tiene un producto dado de baja, que la consulta muestra tachado.
        assert any(p.productos.filter(baja=True).exists() for p in plazos)

    def test_poblar_descuentos_por_expiracion(self, poblado):
        """[CP-534]"""
        descuentos = list(DescPorExpiracion.objects.select_related("producto"))
        expirables = Producto.objects.filter(es_expirable=True, baja=False)
        hoy = timezone.localdate()

        assert descuentos
        assert len(descuentos) < expirables.count()  # no todos tienen descuento
        for descuento in descuentos:
            descuento.full_clean()
            assert descuento.producto.es_expirable and not descuento.producto.baja
            for lote in descuento.lotes.all():
                assert lote.fecha_expiracion >= hoy
                assert lote.cant_unidades > 0
            assert descuento.unidades_por_cargar() >= 0
        # Hay de todo para revisar las pantallas: alguno activo, alguno inactivo y
        # alguno con unidades sin cargar (el aviso de la pestaña, D-236).
        estados = {d.estado_desc for d in descuentos}
        assert estados == {Descuento.EstadoDescuento.ACTIVO, Descuento.EstadoDescuento.INACTIVO}
        assert any(d.unidades_por_cargar() > 0 for d in descuentos)

    def test_repetir_no_duplica_y_limpiar_vuelve_a_cargar(self, poblado):
        """[CP-535]"""
        antes = (
            DescPorPlazo.objects.count(),
            DescPorExpiracion.objects.count(),
            Lote.objects.count(),
        )

        ejecutar("poblar_descuentos")
        assert (
            DescPorPlazo.objects.count(),
            DescPorExpiracion.objects.count(),
            Lote.objects.count(),
        ) == antes

        ejecutar("poblar_descuentos", "--limpiar")
        assert (
            DescPorPlazo.objects.count(),
            DescPorExpiracion.objects.count(),
            Lote.objects.count(),
        ) == antes

    def test_limpiar_el_inventario_borra_tambien_los_descuentos(self, poblado):
        """[CP-536]"""
        # Los descuentos dependen de los productos: limpiar el inventario los borra
        # (con sus lotes) y lo informa.
        salida = StringIO()
        call_command("poblar_inventario", "--limpiar", stdout=salida)

        assert not Descuento.objects.exists()
        assert not Lote.objects.exists()
        assert "descuentos" in salida.getvalue().lower()
        assert Producto.objects.exists()
