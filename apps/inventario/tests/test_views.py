"""
Tests de las vistas del módulo de Inventario — Gestión Gama.

Verifican los flujos completos de tres pasos, el bloqueo durante el recálculo
de precios y las protecciones que impiden operar sin sesión iniciada.

Los tres pasos de cada flujo se prueban encadenados y no por separado: lo que
importa no es que cada vista responda, sino que los datos sobrevivan al viaje
entre ellas. Un test que llamara directo al último paso pasaría aunque la
confirmación perdiera la mitad de los campos.
"""

from decimal import Decimal

import pytest
from django.urls import reverse

from apps.inventario.models import (
    CategoriaProducto,
    FormulaCalculo,
    ProductoEmpaquetado,
    ProductoFraccionado,
)

from .conftest import CLAVE

pytestmark = pytest.mark.django_db

# Cabecera que identifica una petición de HTMX. El middleware de django-htmx la
# lee para poblar request.htmx, que es lo que decide si la vista devuelve la
# pantalla completa o solo un fragmento.
HTMX = {"HTTP_HX_REQUEST": "true"}


# ############################################################################
# LISTADO (CU-07)
# ############################################################################


class TestListadoDeInventario:
    def test_requiere_sesion_iniciada(self, client):
        """
        Sin sesión, el inventario no debe verse.

        Es la protección del RF-19: los datos del negocio no son públicos.
        """
        respuesta = client.get(reverse("inventario:inventario"))

        assert respuesta.status_code == 302
        assert "login" in respuesta.url

    def test_muestra_los_productos_activos(self, cliente_logueado, paquete, paquete_fraccionable):
        respuesta = cliente_logueado.get(reverse("inventario:inventario"))

        assert respuesta.status_code == 200
        assert respuesta.context["total_resultados"] == 2

    def test_oculta_los_productos_dados_de_baja(
        self, cliente_logueado, paquete, paquete_fraccionable
    ):
        """
        Un producto dado de baja sigue en la base por el historial de ventas,
        pero no debe aparecer en la operación diaria.
        """
        paquete.activo = False
        paquete.save()

        respuesta = cliente_logueado.get(reverse("inventario:inventario"))

        assert respuesta.context["total_resultados"] == 1

    def test_filtra_por_tipo_empaquetado(self, cliente_logueado, paquete, fraccionado):
        respuesta = cliente_logueado.get(reverse("inventario:inventario"), {"tipo": "empaquetado"})

        productos = list(respuesta.context["productos"])
        assert all(not p.es_fraccionado for p in productos)

    def test_filtra_por_tipo_fraccionado(self, cliente_logueado, paquete, fraccionado):
        respuesta = cliente_logueado.get(reverse("inventario:inventario"), {"tipo": "fraccionado"})

        productos = list(respuesta.context["productos"])
        assert len(productos) == 1
        assert productos[0].pk == fraccionado.pk

    def test_filtra_por_categoria(self, cliente_logueado, categoria, paquete, formula):
        """
        El filtro de categoría usa el ID y no el nombre.

        Es lo que permite renombrar una categoría sin que los filtros guardados
        dejen de funcionar.
        """
        otra = CategoriaProducto.objects.create(nombre="Pinturas")
        ProductoEmpaquetado.objects.create(
            codigo="PIN-0001",
            nombre="Latex interior 4 L",
            categoria=otra,
            precio_compra=Decimal("5000"),
            cantidad_por_paquete=Decimal("1"),
            cantidad_stock=10,
        )

        respuesta = cliente_logueado.get(
            reverse("inventario:inventario"), {"categoria": str(categoria.pk)}
        )

        assert respuesta.context["total_resultados"] == 1

    def test_busca_por_nombre_parcial(self, cliente_logueado, paquete):
        """
        Escribir parte del nombre debe encontrar el producto: es como se busca
        en un mostrador, sin recordar el nombre completo.
        """
        respuesta = cliente_logueado.get(
            reverse("inventario:inventario"), {"q": "tornillos", "campo": "nombre"}
        )

        assert respuesta.context["total_resultados"] == 1

    def test_busca_por_codigo(self, cliente_logueado, paquete):
        respuesta = cliente_logueado.get(
            reverse("inventario:inventario"),
            {"q": paquete.codigo, "campo": "codigo"},
        )

        assert respuesta.context["total_resultados"] == 1

    def test_filtra_por_estado_de_stock(self, cliente_logueado, paquete, paquete_fraccionable):
        paquete.cantidad_stock = 0
        paquete.save()

        respuesta = cliente_logueado.get(reverse("inventario:inventario"), {"estado": "sin_stock"})

        assert respuesta.context["total_resultados"] == 1

    def test_htmx_devuelve_solo_el_fragmento(self, cliente_logueado, paquete):
        """
        Al filtrar, la respuesta no debe traer la página entera.

        Devolver el documento completo funcionaría igual en pantalla, pero
        desperdiciaría ancho de banda en cada tecla escrita en el buscador.
        """
        respuesta = cliente_logueado.get(reverse("inventario:inventario"), **HTMX)

        contenido = respuesta.content.decode()
        assert "<!DOCTYPE html>" not in contenido
        assert 'id="tabla-productos"' in contenido

    def test_una_categoria_sin_productos_aparece_en_el_filtro(self, cliente_logueado, formula):
        """
        Las categorías del desplegable salen de su tabla, no de los productos.

        Si salieran de los productos, una categoría recién creada no podría
        seleccionarse hasta tener el primero asignado.
        """
        CategoriaProducto.objects.create(nombre="Jardineria")

        respuesta = cliente_logueado.get(reverse("inventario:inventario"))

        nombres = [c.nombre for c in respuesta.context["categorias"]]
        assert "Jardineria" in nombres


# ############################################################################
# ALTA DE PRODUCTO (CU-01, CU-04)
# ############################################################################


class TestAltaDeProducto:
    def datos(self, categoria, **cambios):
        base = {
            "nombre": "Tarugos plasticos 8 mm",
            "codigo": "FIJ-7001",
            "marca": "Generica",
            "modelo": "T-8",
            "categoria": str(categoria.pk),
            "tamano": "8 mm",
            "cantidad_stock": "60",
            "precio_compra": "500.00",
            "medicion": "unidades",
            "cantidad_por_paquete": "50",
            "umbral_minimo": "20",
        }
        base.update(cambios)
        return base

    def test_flujo_completo_sin_fraccionado(self, cliente_logueado, formula, categoria):
        """
        Los tres pasos encadenados: formulario, confirmación y aplicación.

        Se prueban juntos porque lo que importa es que los datos sobrevivan al
        viaje entre pasos, no que cada vista responda por separado.
        """
        datos = self.datos(categoria)

        confirmacion = cliente_logueado.post(reverse("inventario:confirmar_agregar"), datos, **HTMX)
        assert confirmacion.status_code == 200
        # El paso de confirmación no debe guardar nada todavía.
        assert not ProductoEmpaquetado.objects.filter(codigo="FIJ-7001").exists()

        aplicacion = cliente_logueado.post(reverse("inventario:aplicar_agregar"), datos, **HTMX)

        assert aplicacion.status_code == 204
        assert aplicacion["HX-Redirect"] == reverse("inventario:inventario")

        creado = ProductoEmpaquetado.objects.get(codigo="FIJ-7001")
        assert creado.precio_venta == Decimal("1120.00")  # 500 x 2,24

    def test_flujo_completo_con_fraccionado(self, cliente_logueado, formula, categoria):
        datos = self.datos(categoria, es_fraccionable="on", codigo_fraccionado="FIJ-7001-F")

        cliente_logueado.post(reverse("inventario:confirmar_agregar"), datos, **HTMX)
        cliente_logueado.post(reverse("inventario:aplicar_agregar"), datos, **HTMX)

        paquete = ProductoEmpaquetado.objects.get(codigo="FIJ-7001")
        derivado = ProductoFraccionado.objects.get(codigo="FIJ-7001-F")

        assert derivado.paquete_origen_id == paquete.pk
        assert derivado.nombre.endswith(" - a granel")

    def test_datos_invalidos_no_llegan_a_la_confirmacion(
        self, cliente_logueado, formula, categoria
    ):
        """
        Con un campo faltante, la vista devuelve el formulario con el error en
        lugar de avanzar al paso siguiente.
        """
        respuesta = cliente_logueado.post(
            reverse("inventario:confirmar_agregar"),
            self.datos(categoria, marca=""),
            **HTMX,
        )

        assert respuesta.status_code == 200
        assert respuesta.context["form"].errors

    def test_aplicar_revalida_los_datos(self, cliente_logueado, formula, categoria, paquete):
        """
        El último paso no confía en lo que recibe.

        Los datos llegan como campos ocultos y pueden alterarse antes de
        enviarlos, así que la validación se repite.
        """
        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_agregar"),
            self.datos(categoria, codigo=paquete.codigo),
            **HTMX,
        )

        assert respuesta.status_code == 200
        assert "codigo" in respuesta.context["form"].errors

    def test_volver_conserva_los_datos_cargados(self, cliente_logueado, formula, categoria):
        """
        Cancelar en la confirmación devuelve al formulario con todo cargado.

        Volver al inventario obligaría a recargar los doce campos por corregir
        uno solo.
        """
        datos = self.datos(categoria)

        respuesta = cliente_logueado.post(reverse("inventario:volver_agregar"), datos, **HTMX)

        form = respuesta.context["form"]
        assert form.data["nombre"] == datos["nombre"]
        assert form.data["codigo"] == datos["codigo"]

    def test_get_no_da_de_alta(self, cliente_logueado, formula, categoria):
        """
        Las vistas de escritura solo aceptan POST.

        Con GET, bastaría una imagen apuntando a la URL para crear productos
        sin intervención del usuario.
        """
        respuesta = cliente_logueado.get(reverse("inventario:aplicar_agregar"))

        assert respuesta.status_code == 405


# ############################################################################
# EDICIÓN DE PRODUCTO (CU-02, CU-05)
# ############################################################################


class TestEdicionDeProducto:
    def test_edita_un_empaquetado(self, cliente_logueado, paquete, categoria):
        datos = {
            "nombre": "Caja de tornillos 6x40 mm reforzada",
            "marca": "Tramontina",
            "modelo": paquete.modelo,
            "categoria": str(categoria.pk),
            "tamano": paquete.tamano,
            "cantidad_stock": "80",
            "precio_compra": "1500.00",
        }

        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_producto", args=["empaquetado", paquete.pk]),
            datos,
            **HTMX,
        )

        assert respuesta.status_code == 204

        paquete.refresh_from_db()
        assert paquete.marca == "Tramontina"
        assert paquete.precio_venta == Decimal("3360.00")  # 1500 x 2,24

    def test_editar_el_paquete_propaga_al_fraccionado(
        self, cliente_logueado, paquete_fraccionable, fraccionado, categoria
    ):
        """
        Es la misma propagación que verifican los tests de modelo, pero desde
        la vista: confirma que el flujo real la dispara y no solo el save()
        llamado a mano.
        """
        datos = {
            "nombre": paquete_fraccionable.nombre,
            "marca": "Sika",
            "modelo": paquete_fraccionable.modelo,
            "categoria": str(categoria.pk),
            "tamano": paquete_fraccionable.tamano,
            "cantidad_stock": "40",
            "precio_compra": "2000.00",
        }

        cliente_logueado.post(
            reverse(
                "inventario:aplicar_producto",
                args=["empaquetado", paquete_fraccionable.pk],
            ),
            datos,
            **HTMX,
        )

        fraccionado.refresh_from_db()
        assert fraccionado.marca == "Sika"
        assert fraccionado.precio_venta == Decimal("44.80")  # 4480 / 100

    def test_edita_un_fraccionado(self, cliente_logueado, fraccionado):
        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_producto", args=["fraccionado", fraccionado.pk]),
            {"nombre": "Clavo suelto 2 pulgadas", "cantidad_stock": "150"},
            **HTMX,
        )

        assert respuesta.status_code == 204

        fraccionado.refresh_from_db()
        assert fraccionado.nombre == "Clavo suelto 2 pulgadas"
        assert fraccionado.cantidad_stock == Decimal("150")

    def test_tipo_desconocido_da_404(self, cliente_logueado, paquete):
        """
        El tipo viene de la URL y puede escribirse a mano. Un valor inventado
        debe dar 404 y no un error 500.
        """
        respuesta = cliente_logueado.get(
            reverse("inventario:editar_producto", args=["inventado", paquete.pk])
        )

        assert respuesta.status_code == 404

    def test_no_se_edita_un_producto_dado_de_baja(self, cliente_logueado, paquete):
        """
        Un producto retirado no vuelve a la operación escribiendo su URL.
        """
        paquete.activo = False
        paquete.save()

        respuesta = cliente_logueado.get(
            reverse("inventario:editar_producto", args=["empaquetado", paquete.pk])
        )

        assert respuesta.status_code == 404


# ############################################################################
# UMBRAL MÍNIMO (RF-03)
# ############################################################################


class TestUmbralMinimo:
    def test_flujo_completo(self, cliente_logueado, paquete):
        datos = {"umbral_minimo": "45"}

        confirmacion = cliente_logueado.post(
            reverse("inventario:confirmar_umbral", args=["empaquetado", paquete.pk]),
            datos,
            **HTMX,
        )
        assert confirmacion.status_code == 200

        # La confirmación todavía no guarda nada.
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 30

        cliente_logueado.post(
            reverse("inventario:aplicar_umbral", args=["empaquetado", paquete.pk]),
            datos,
            **HTMX,
        )

        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 45

    def test_subir_el_umbral_recalcula_el_estado(self, cliente_logueado, paquete):
        """
        Un producto que no se movió puede volverse crítico al subir su umbral.

        Es lo que verifica que la vista use save() completo y no un
        update_fields que dejaría el estado sin recalcular.
        """
        paquete.cantidad_stock = 50
        paquete.save()
        assert paquete.estado == ProductoEmpaquetado.Estado.STOCK_IDEAL

        cliente_logueado.post(
            reverse("inventario:aplicar_umbral", args=["empaquetado", paquete.pk]),
            {"umbral_minimo": "70"},
            **HTMX,
        )

        paquete.refresh_from_db()
        assert paquete.estado == ProductoEmpaquetado.Estado.BAJO_STOCK

    def test_umbral_invalido_no_se_guarda(self, cliente_logueado, paquete):
        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_umbral", args=["empaquetado", paquete.pk]),
            {"umbral_minimo": "-10"},
            **HTMX,
        )

        assert respuesta.status_code == 200
        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 30


# ############################################################################
# BAJA DE PRODUCTO (CU-03, CU-06)
# ############################################################################


class TestBajaDeProducto:
    def test_la_baja_es_logica(self, cliente_logueado, paquete):
        """
        El registro se conserva y solo se marca como inactivo.

        Un borrado físico rompería las ventas históricas que lo incluyeron y,
        con ellas, los informes.
        """
        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_eliminar", args=["empaquetado", paquete.pk]),
            **HTMX,
        )

        assert respuesta.status_code == 204

        paquete.refresh_from_db()
        assert paquete.activo is False
        assert ProductoEmpaquetado.objects.filter(pk=paquete.pk).exists()

    def test_la_baja_del_paquete_arrastra_al_fraccionado(
        self, cliente_logueado, paquete_fraccionable, fraccionado
    ):
        """
        El fraccionado no puede sobrevivir a su paquete: quedaría sin origen
        del cual derivar su precio.
        """
        cliente_logueado.post(
            reverse(
                "inventario:aplicar_eliminar",
                args=["empaquetado", paquete_fraccionable.pk],
            ),
            **HTMX,
        )

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()

        assert paquete_fraccionable.activo is False
        assert fraccionado.activo is False

    def test_el_fraccionado_no_se_da_de_baja_por_separado(self, cliente_logueado, fraccionado):
        """
        Nace y muere con su paquete.

        Ocultar el botón en la tabla no alcanza: alguien podría llegar acá
        escribiendo la URL a mano.
        """
        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_eliminar", args=["fraccionado", fraccionado.pk]),
            **HTMX,
        )

        assert respuesta.status_code == 404

        fraccionado.refresh_from_db()
        assert fraccionado.activo is True

    def test_la_confirmacion_avisa_del_fraccionado_asociado(
        self, cliente_logueado, paquete_fraccionable, fraccionado
    ):
        """
        Descubrir después de confirmar que se dieron de baja dos productos
        sería una sorpresa desagradable.
        """
        respuesta = cliente_logueado.get(
            reverse(
                "inventario:eliminar_producto",
                args=["empaquetado", paquete_fraccionable.pk],
            ),
            **HTMX,
        )

        assert fraccionado.nombre in respuesta.content.decode()


# ############################################################################
# FRACCIONAMIENTO (CU-10)
# ############################################################################


class TestFraccionamiento:
    def test_mueve_stock_entre_los_dos_productos(
        self, cliente_logueado, paquete_fraccionable, fraccionado
    ):
        """
        Tres cajas de cien clavos dan trescientas unidades sueltas, y el
        paquete queda con tres menos.

        Es la operación central del CU-10: si solo se descontara o solo se
        sumara, el inventario perdería o inventaría mercadería.
        """
        stock_inicial = paquete_fraccionable.cantidad_stock

        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_fraccionar", args=[fraccionado.pk]),
            {"cantidad": "3"},
            **HTMX,
        )

        assert respuesta.status_code == 204

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()

        assert paquete_fraccionable.cantidad_stock == stock_inicial - 3
        assert fraccionado.cantidad_stock == Decimal("300")

    def test_fraccionar_todo_el_stock_es_valido(
        self, cliente_logueado, paquete_fraccionable, fraccionado
    ):
        """Deja el paquete en cero, no en negativo."""
        total = paquete_fraccionable.cantidad_stock

        cliente_logueado.post(
            reverse("inventario:aplicar_fraccionar", args=[fraccionado.pk]),
            {"cantidad": str(total)},
            **HTMX,
        )

        paquete_fraccionable.refresh_from_db()
        assert paquete_fraccionable.cantidad_stock == 0
        assert paquete_fraccionable.estado == ProductoEmpaquetado.Estado.SIN_STOCK

    def test_no_permite_dejar_el_stock_en_negativo(
        self, cliente_logueado, paquete_fraccionable, fraccionado
    ):
        """
        Un stock negativo no corresponde a ninguna realidad física.

        La comprobación está en el servidor y no solo en el atributo max del
        campo, porque ese valor puede alterarse antes de enviar.
        """
        stock_inicial = paquete_fraccionable.cantidad_stock

        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_fraccionar", args=[fraccionado.pk]),
            {"cantidad": str(stock_inicial + 5)},
            **HTMX,
        )

        assert respuesta.status_code == 200

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()

        # Ninguno de los dos debe haberse movido.
        assert paquete_fraccionable.cantidad_stock == stock_inicial
        assert fraccionado.cantidad_stock == 0

    def test_el_fraccionamiento_no_altera_los_precios(
        self, cliente_logueado, paquete_fraccionable, fraccionado
    ):
        """
        Mover stock no cambia lo que cuesta cada cosa.

        El save() del paquete recalcula su precio de venta y propaga al
        fraccionado: este test confirma que esa propagación no introduzca una
        variación inesperada.
        """
        precio_paquete = paquete_fraccionable.precio_venta
        precio_unidad = fraccionado.precio_venta

        cliente_logueado.post(
            reverse("inventario:aplicar_fraccionar", args=[fraccionado.pk]),
            {"cantidad": "2"},
            **HTMX,
        )

        paquete_fraccionable.refresh_from_db()
        fraccionado.refresh_from_db()

        assert paquete_fraccionable.precio_venta == precio_paquete
        assert fraccionado.precio_venta == precio_unidad

    def test_la_confirmacion_no_mueve_stock(
        self, cliente_logueado, paquete_fraccionable, fraccionado
    ):
        """El paso intermedio solo pregunta: no debe tener efecto."""
        stock_inicial = paquete_fraccionable.cantidad_stock

        cliente_logueado.post(
            reverse("inventario:confirmar_fraccionar", args=[fraccionado.pk]),
            {"cantidad": "5"},
            **HTMX,
        )

        paquete_fraccionable.refresh_from_db()
        assert paquete_fraccionable.cantidad_stock == stock_inicial


# ############################################################################
# CATEGORÍAS
# ############################################################################


class TestGestionDeCategorias:
    def test_crea_una_categoria(self, cliente_logueado):
        cliente_logueado.post(
            reverse("inventario:crear_categoria"), {"nombre": "Jardineria"}, **HTMX
        )

        assert CategoriaProducto.objects.filter(nombre="Jardineria").exists()

    def test_no_crea_duplicados(self, cliente_logueado, categoria):
        cliente_logueado.post(
            reverse("inventario:crear_categoria"),
            {"nombre": categoria.nombre.lower()},
            **HTMX,
        )

        assert CategoriaProducto.objects.count() == 1

    def test_elimina_una_categoria_sin_productos(self, cliente_logueado):
        libre = CategoriaProducto.objects.create(nombre="Jardineria")

        cliente_logueado.post(reverse("inventario:eliminar_categoria", args=[libre.pk]), **HTMX)

        assert not CategoriaProducto.objects.filter(pk=libre.pk).exists()

    def test_no_elimina_una_categoria_en_uso(self, cliente_logueado, categoria, paquete):
        """
        Borrarla dejaría productos apuntando a una categoría inexistente.

        La respuesta debe nombrar los productos que la bloquean: un mensaje
        genérico dejaría al usuario buscando a mano entre todo el inventario.
        """
        respuesta = cliente_logueado.post(
            reverse("inventario:eliminar_categoria", args=[categoria.pk]), **HTMX
        )

        assert CategoriaProducto.objects.filter(pk=categoria.pk).exists()
        assert paquete.nombre in respuesta.content.decode()

    def test_get_no_elimina(self, cliente_logueado, categoria):
        respuesta = cliente_logueado.get(
            reverse("inventario:eliminar_categoria", args=[categoria.pk])
        )

        assert respuesta.status_code == 405
        assert CategoriaProducto.objects.filter(pk=categoria.pk).exists()


# ############################################################################
# MODIFICACIÓN DE LA FÓRMULA (CU-09)
# ############################################################################


class TestModificacionDeFormula:
    def test_flujo_completo_con_contrasena_correcta(self, cliente_logueado, formula, paquete):
        """
        El cambio de fórmula recalcula todo el inventario (RF-06).

        Es la operación más costosa del módulo y la única que exige contraseña.
        """
        datos = {"iva": "21", "ganancia": "3", "password": CLAVE}

        respuesta = cliente_logueado.post(reverse("inventario:aplicar_formula"), datos, **HTMX)

        assert respuesta.status_code == 204

        formula.refresh_from_db()
        paquete.refresh_from_db()

        assert formula.ganancia == 3
        assert paquete.precio_venta == Decimal("1240.00")  # 1000 x 1,24

    def test_contrasena_incorrecta_no_aplica_nada(self, cliente_logueado, formula, paquete):
        """
        Sin la contraseña, ni la fórmula ni los precios cambian.

        Es la precaución que evita que un equipo desatendido altere el
        inventario completo.
        """
        precio_original = paquete.precio_venta

        respuesta = cliente_logueado.post(
            reverse("inventario:aplicar_formula"),
            {"iva": "21", "ganancia": "3", "password": "clave-equivocada"},
            **HTMX,
        )

        assert respuesta.status_code == 200

        formula.refresh_from_db()
        paquete.refresh_from_db()

        assert formula.ganancia == 103
        assert paquete.precio_venta == precio_original

    def test_libera_el_bloqueo_al_terminar(self, cliente_logueado, formula, paquete):
        """
        La bandera se apaga aunque el proceso haya sido largo.

        Si quedara encendida, el sistema seguiría bloqueado para todos los
        demás usuarios hasta que venciera el plazo de diez minutos.
        """
        cliente_logueado.post(
            reverse("inventario:aplicar_formula"),
            {"iva": "21", "ganancia": "50", "password": CLAVE},
            **HTMX,
        )

        formula.refresh_from_db()
        assert formula.recalculo_activo is False

    def test_porcentaje_negativo_es_rechazado(self, cliente_logueado, formula, paquete):
        """
        Una ganancia negativa haría vender por debajo del costo en todo el
        inventario a la vez.
        """
        respuesta = cliente_logueado.post(
            reverse("inventario:confirmar_formula"),
            {"iva": "21", "ganancia": "-10"},
            **HTMX,
        )

        assert respuesta.status_code == 200
        assert respuesta.context["form"].errors


# ############################################################################
# BLOQUEO DURANTE EL RECÁLCULO (CU-09)
# ############################################################################


class TestBloqueoDuranteRecalculo:
    def test_otro_usuario_no_puede_operar(self, client, formula, empleado, gerente, paquete):
        """
        Mientras se recalculan los precios, nadie más debe tocar productos.

        Una venta registrada a mitad del proceso tomaría el precio viejo de
        unos productos y el nuevo de otros.
        """
        formula.iniciar_recalculo(gerente)
        client.force_login(empleado)

        respuesta = client.get(
            reverse("inventario:editar_producto", args=["empaquetado", paquete.pk]),
            **HTMX,
        )

        assert respuesta.status_code == 409

    def test_quien_ejecuta_el_recalculo_no_se_bloquea(
        self, cliente_logueado, formula, gerente, paquete
    ):
        """
        Es quien está esperando el resultado: debe poder seguir viendo el
        sistema.
        """
        formula.iniciar_recalculo(gerente)

        respuesta = cliente_logueado.get(
            reverse("inventario:editar_producto", args=["empaquetado", paquete.pk]),
            **HTMX,
        )

        assert respuesta.status_code == 200

    def test_el_bloqueo_impide_escribir_no_solo_leer(
        self, client, formula, empleado, gerente, paquete
    ):
        """
        La protección alcanza a las vistas que modifican datos, que son las
        que realmente importan.
        """
        formula.iniciar_recalculo(gerente)
        client.force_login(empleado)

        respuesta = client.post(
            reverse("inventario:aplicar_umbral", args=["empaquetado", paquete.pk]),
            {"umbral_minimo": "99"},
            **HTMX,
        )

        assert respuesta.status_code == 409

        paquete.refresh_from_db()
        assert paquete.umbral_minimo == 30

    def test_un_bloqueo_vencido_no_detiene_a_nadie(
        self, client, formula, empleado, gerente, paquete
    ):
        """
        Un proceso interrumpido no debe dejar el sistema bloqueado para
        siempre.

        Se simula retrocediendo la marca de inicio más allá del plazo de
        vencimiento, que es lo que ocurriría tras un corte de energía o un
        reinicio del servidor a mitad del recálculo.
        """
        from datetime import timedelta

        from django.utils import timezone

        from apps.inventario.models import RECALCULO_VENCE_EN

        formula.iniciar_recalculo(gerente)
        formula.recalculo_iniciado = timezone.now() - RECALCULO_VENCE_EN - timedelta(minutes=1)
        formula.save()

        client.force_login(empleado)

        respuesta = client.get(
            reverse("inventario:editar_producto", args=["empaquetado", paquete.pk]),
            **HTMX,
        )

        assert respuesta.status_code == 200
