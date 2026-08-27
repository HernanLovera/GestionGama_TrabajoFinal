"""
Tests de las vistas del módulo de Descuentos — Gestión Gama.

Verifican los flujos completos de tres pasos, el filtrado por pestaña y las
protecciones que impiden operar sin sesión iniciada.

Los pasos se prueban encadenados y no por separado: lo que importa no es que
cada vista responda, sino que los datos sobrevivan al viaje entre ellas. Un test
que llamara directo al último paso pasaría aunque la confirmación perdiera la
mitad de los campos.
"""

import json
from datetime import date, timedelta

import pytest
from django.urls import reverse

from apps.descuentos.models import (
    DescuentoExpiracion,
    DescuentoNormal,
    DescuentoPlazo,
    Lote,
)

pytestmark = pytest.mark.django_db

# Cabecera que identifica una petición de HTMX. El middleware de django-htmx la
# lee para poblar request.htmx.
HTMX = {"HTTP_HX_REQUEST": "true"}


def fecha_futura(dias=10):
    """Devuelve una fecha ISO en el futuro, para los lotes de prueba."""
    return (date.today() + timedelta(days=dias)).isoformat()


# ############################################################################
# LISTADO Y PESTAÑAS
# ############################################################################


class TestListado:
    def test_requiere_sesion_iniciada(self, client):
        """Los datos del negocio no son públicos (RF-19)."""
        respuesta = client.get(reverse("descuentos:descuentos"))

        assert respuesta.status_code == 302
        assert "login" in respuesta.url

    def test_abre_en_la_pestana_normal(self, cliente_logueado):
        """
        Los descuentos normales son el tipo más simple y el más habitual, así
        que la pantalla abre en ellos.
        """
        respuesta = cliente_logueado.get(reverse("descuentos:descuentos"))

        assert respuesta.context["pestana"] == "normal"

    def test_cada_pestana_muestra_lo_suyo(
        self, cliente_logueado, descuento_normal, descuento_plazo, descuento_expiracion
    ):
        """
        Los tres tipos no comparten estructura, así que cada pestaña trabaja
        sobre su propio conjunto.
        """
        for pestana, esperado in (
            ("normal", 1),
            ("plazo", 1),
            ("expiracion", 1),
        ):
            respuesta = cliente_logueado.get(reverse("descuentos:descuentos"), {"pestana": pestana})
            assert respuesta.context["total_resultados"] == esperado

    def test_una_pestana_desconocida_cae_en_la_de_defecto(self, cliente_logueado):
        """
        El parámetro viene de la URL y puede escribirse a mano. Un valor
        inventado no debe romper la pantalla.
        """
        respuesta = cliente_logueado.get(reverse("descuentos:descuentos"), {"pestana": "inventada"})

        assert respuesta.status_code == 200
        assert respuesta.context["pestana"] == "normal"

    def test_filtra_por_activos(self, cliente_logueado, producto):
        DescuentoNormal.objects.create(
            nombre="Encendido", porcentaje=10, producto_empaquetado=producto
        )
        DescuentoNormal.objects.create(
            nombre="Apagado",
            porcentaje=20,
            producto_empaquetado=producto,
            activo=False,
        )

        respuesta = cliente_logueado.get(
            reverse("descuentos:descuentos"),
            {"pestana": "normal", "estado": "activos"},
        )

        assert respuesta.context["total_resultados"] == 1

    def test_filtra_por_inactivos(self, cliente_logueado, producto):
        DescuentoNormal.objects.create(
            nombre="Encendido", porcentaje=10, producto_empaquetado=producto
        )
        DescuentoNormal.objects.create(
            nombre="Apagado",
            porcentaje=20,
            producto_empaquetado=producto,
            activo=False,
        )

        respuesta = cliente_logueado.get(
            reverse("descuentos:descuentos"),
            {"pestana": "normal", "estado": "inactivos"},
        )

        assert respuesta.context["total_resultados"] == 1

    def test_busca_por_nombre(self, cliente_logueado, descuento_normal):
        respuesta = cliente_logueado.get(
            reverse("descuentos:descuentos"),
            {"pestana": "normal", "q": "martillo"},
        )

        assert respuesta.context["total_resultados"] == 1

    def test_la_busqueda_ignora_mayusculas(self, cliente_logueado, descuento_normal):
        respuesta = cliente_logueado.get(
            reverse("descuentos:descuentos"),
            {"pestana": "normal", "q": "PROMO"},
        )

        assert respuesta.context["total_resultados"] == 1

    def test_el_estado_del_expiracion_depende_de_los_lotes(
        self, cliente_logueado, descuento_expiracion
    ):
        """
        Sin lotes figura inactivo, aunque no exista una bandera que lo diga: el
        filtro debe reflejar esa regla y no un campo guardado.
        """
        respuesta = cliente_logueado.get(
            reverse("descuentos:descuentos"),
            {"pestana": "expiracion", "estado": "inactivos"},
        )

        assert respuesta.context["total_resultados"] == 1

    def test_limpia_los_lotes_vencidos_al_abrir(self, cliente_logueado, descuento_expiracion):
        """
        Un lote vencido no representa mercadería vendible, y dejarlo haría
        figurar como activo un descuento que ya no puede aplicarse.
        """
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() - timedelta(days=2),
            cantidad=5,
        )

        cliente_logueado.get(reverse("descuentos:descuentos"), {"pestana": "expiracion"})

        assert Lote.objects.count() == 0


# ############################################################################
# ALTA DE DESCUENTO NORMAL (RF-07)
# ############################################################################


class TestAltaNormal:
    def datos(self, producto, **cambios):
        base = {
            "nombre": "Promo nueva",
            "porcentaje": "30",
            "producto": f"empaquetado-{producto.pk}",
        }
        return {**base, **cambios}

    def test_flujo_completo(self, cliente_logueado, producto):
        """
        Los tres pasos encadenados. Se verifica además que la confirmación no
        guarde nada todavía.
        """
        datos = self.datos(producto)

        confirmacion = cliente_logueado.post(
            reverse("descuentos:confirmar_descuento"), datos, **HTMX
        )
        assert confirmacion.status_code == 200
        assert not DescuentoNormal.objects.filter(nombre="Promo nueva").exists()

        aplicacion = cliente_logueado.post(reverse("descuentos:aplicar_descuento"), datos, **HTMX)

        assert aplicacion.status_code == 204
        assert "HX-Redirect" in aplicacion

        creado = DescuentoNormal.objects.get(nombre="Promo nueva")
        assert creado.producto_empaquetado == producto

    def test_datos_invalidos_no_avanzan(self, cliente_logueado, producto):
        respuesta = cliente_logueado.post(
            reverse("descuentos:confirmar_descuento"),
            self.datos(producto, porcentaje="150"),
            **HTMX,
        )

        assert respuesta.status_code == 200
        assert respuesta.context["form"].errors

    def test_aplicar_revalida(self, cliente_logueado, producto):
        """
        El último paso no confía en lo que recibe: los datos llegan como campos
        ocultos y pueden alterarse antes de enviarse.
        """
        respuesta = cliente_logueado.post(
            reverse("descuentos:aplicar_descuento"),
            self.datos(producto, porcentaje="0"),
            **HTMX,
        )

        assert respuesta.status_code == 200
        assert not DescuentoNormal.objects.filter(nombre="Promo nueva").exists()

    def test_volver_conserva_los_datos(self, cliente_logueado, producto):
        """
        Cancelar en la confirmación devuelve al formulario con todo cargado, en
        lugar de obligar a buscar el producto de nuevo.
        """
        datos = self.datos(producto)

        respuesta = cliente_logueado.post(reverse("descuentos:volver_descuento"), datos, **HTMX)

        assert respuesta.context["form"].data["nombre"] == "Promo nueva"
        assert respuesta.context["seleccionado"]["nombre"] == producto.nombre

    def test_get_no_da_de_alta(self, cliente_logueado):
        """
        Con GET, bastaría una imagen apuntando a la URL para crear descuentos
        sin intervención del usuario.
        """
        respuesta = cliente_logueado.get(reverse("descuentos:aplicar_descuento"))

        assert respuesta.status_code == 405


# ############################################################################
# GESTIÓN DE DESCUENTOS NORMALES
# ############################################################################


class TestGestionNormal:
    def test_edita_nombre_y_porcentaje(self, cliente_logueado, descuento_normal):
        respuesta = cliente_logueado.post(
            reverse("descuentos:aplicar_editar_descuento", args=[descuento_normal.pk]),
            {"nombre": "Promo corregida", "porcentaje": "40"},
            **HTMX,
        )

        assert respuesta.status_code == 204

        descuento_normal.refresh_from_db()
        assert descuento_normal.nombre == "Promo corregida"
        assert descuento_normal.porcentaje == 40

    def test_la_edicion_no_cambia_el_producto(self, cliente_logueado, descuento_normal, producto):
        """
        Cambiarlo equivaldría a crear un descuento distinto, y ocultaría que el
        producto anterior dejó de tener esa oferta.
        """
        cliente_logueado.post(
            reverse("descuentos:aplicar_editar_descuento", args=[descuento_normal.pk]),
            {"nombre": "Otra", "porcentaje": "40", "producto": "empaquetado-9999"},
            **HTMX,
        )

        descuento_normal.refresh_from_db()
        assert descuento_normal.producto_empaquetado == producto

    def test_elimina_definitivamente(self, cliente_logueado, descuento_normal):
        """
        A diferencia de los productos, la baja es física: un descuento no forma
        parte del historial de ventas por sí mismo.
        """
        cliente_logueado.post(
            reverse("descuentos:aplicar_eliminar_descuento", args=[descuento_normal.pk]),
            **HTMX,
        )

        assert not DescuentoNormal.objects.filter(pk=descuento_normal.pk).exists()

    def test_desactiva(self, cliente_logueado, descuento_normal):
        cliente_logueado.post(
            reverse("descuentos:desactivar_descuento", args=[descuento_normal.pk]),
            **HTMX,
        )

        descuento_normal.refresh_from_db()
        assert descuento_normal.activo is False

    def test_activa(self, cliente_logueado, descuento_normal):
        descuento_normal.activo = False
        descuento_normal.save()

        cliente_logueado.post(
            reverse("descuentos:activar_descuento", args=[descuento_normal.pk]),
            **HTMX,
        )

        descuento_normal.refresh_from_db()
        assert descuento_normal.activo is True

    def test_el_cambio_de_estado_no_toca_lo_demas(self, cliente_logueado, descuento_normal):
        """
        Se guarda solo esa columna, para no pisar una edición hecha en paralelo.
        """
        cliente_logueado.post(
            reverse("descuentos:desactivar_descuento", args=[descuento_normal.pk]),
            **HTMX,
        )

        descuento_normal.refresh_from_db()
        assert descuento_normal.nombre == "Promo martillos"
        assert descuento_normal.porcentaje == 25

    def test_get_no_cambia_el_estado(self, cliente_logueado, descuento_normal):
        respuesta = cliente_logueado.get(
            reverse("descuentos:desactivar_descuento", args=[descuento_normal.pk])
        )

        assert respuesta.status_code == 405

        descuento_normal.refresh_from_db()
        assert descuento_normal.activo is True


# ############################################################################
# ALTA Y GESTIÓN DE PLAZOS (RF-08)
# ############################################################################


class TestPlazos:
    def datos(self, **cambios):
        base = {
            "nombre": "Plazo nuevo",
            "porcentaje": "15",
            "fecha_inicio": "01/06",
            "fecha_fin": "31/08",
            "productos": "",
        }
        return {**base, **cambios}

    def test_flujo_completo_con_productos(self, cliente_logueado, producto):
        datos = self.datos(productos=f"empaquetado-{producto.pk}")

        cliente_logueado.post(reverse("descuentos:confirmar_plazo"), datos, **HTMX)
        aplicacion = cliente_logueado.post(reverse("descuentos:aplicar_plazo"), datos, **HTMX)

        assert aplicacion.status_code == 204

        creado = DescuentoPlazo.objects.get(nombre="Plazo nuevo")
        assert creado.cantidad_productos == 1
        assert (creado.dia_inicio, creado.mes_inicio) == (1, 6)
        assert (creado.dia_fin, creado.mes_fin) == (31, 8)

    def test_fecha_invalida_no_avanza(self, cliente_logueado):
        respuesta = cliente_logueado.post(
            reverse("descuentos:confirmar_plazo"),
            self.datos(fecha_inicio="31/02"),
            **HTMX,
        )

        assert respuesta.status_code == 200
        assert respuesta.context["form"].errors

    def test_edita_las_fechas(self, cliente_logueado, descuento_plazo):
        cliente_logueado.post(
            reverse("descuentos:aplicar_editar_plazo", args=[descuento_plazo.pk]),
            {
                "nombre": descuento_plazo.nombre,
                "porcentaje": "20",
                "fecha_inicio": "15/03",
                "fecha_fin": "20/05",
                "productos": "",
            },
            **HTMX,
        )

        descuento_plazo.refresh_from_db()

        assert descuento_plazo.desde_texto == "15/03"
        assert descuento_plazo.hasta_texto == "20/05"

    def test_la_edicion_reemplaza_la_lista_de_productos(
        self, cliente_logueado, descuento_plazo, fraccionado
    ):
        """
        Lo que el usuario ve en pantalla es la lista definitiva: un producto que
        quitó debe desaparecer y no quedar porque ya estaba.
        """
        cliente_logueado.post(
            reverse("descuentos:aplicar_editar_plazo", args=[descuento_plazo.pk]),
            {
                "nombre": descuento_plazo.nombre,
                "porcentaje": "15",
                "fecha_inicio": "01/06",
                "fecha_fin": "31/08",
                "productos": f"fraccionado-{fraccionado.pk}",
            },
            **HTMX,
        )

        descuento_plazo.refresh_from_db()

        assert descuento_plazo.productos_empaquetados.count() == 0
        assert descuento_plazo.productos_fraccionados.count() == 1

    def test_elimina(self, cliente_logueado, descuento_plazo):
        cliente_logueado.post(
            reverse("descuentos:aplicar_eliminar_plazo", args=[descuento_plazo.pk]),
            **HTMX,
        )

        assert not DescuentoPlazo.objects.filter(pk=descuento_plazo.pk).exists()

    def test_desactivar_no_borra_los_productos(self, cliente_logueado, descuento_plazo):
        """
        Desactivar es reversible: los productos deben seguir ahí para cuando se
        reactive la próxima temporada.
        """
        cliente_logueado.post(
            reverse("descuentos:desactivar_plazo", args=[descuento_plazo.pk]),
            **HTMX,
        )

        descuento_plazo.refresh_from_db()

        assert descuento_plazo.activo is False
        assert descuento_plazo.cantidad_productos == 1


# ############################################################################
# ALTA Y GESTIÓN POR EXPIRACIÓN (RF-09)
# ############################################################################


class TestExpiracion:
    def datos(self, producto, **cambios):
        base = {
            "nombre": "Expiracion nueva",
            "porcentaje": "20",
            "dias_anticipacion": "30",
            "producto": f"empaquetado-{producto.pk}",
            "lotes": "",
        }
        return {**base, **cambios}

    def test_flujo_completo_con_lotes(self, cliente_logueado, producto_expirable):
        lotes = json.dumps([{"fecha": fecha_futura(10), "cantidad": 5}])
        datos = self.datos(producto_expirable, lotes=lotes)

        cliente_logueado.post(reverse("descuentos:confirmar_expiracion"), datos, **HTMX)
        aplicacion = cliente_logueado.post(reverse("descuentos:aplicar_expiracion"), datos, **HTMX)

        assert aplicacion.status_code == 204

        creado = DescuentoExpiracion.objects.get(nombre="Expiracion nueva")
        assert creado.lotes.count() == 1
        assert creado.activo is True

    def test_alta_sin_lotes_queda_inactiva(self, cliente_logueado, producto_expirable):
        datos = self.datos(producto_expirable)

        cliente_logueado.post(reverse("descuentos:aplicar_expiracion"), datos, **HTMX)

        creado = DescuentoExpiracion.objects.get(nombre="Expiracion nueva")
        assert creado.activo is False

    def test_producto_sin_vencimiento_no_avanza(self, cliente_logueado, producto):
        respuesta = cliente_logueado.post(
            reverse("descuentos:confirmar_expiracion"),
            self.datos(producto),
            **HTMX,
        )

        assert respuesta.status_code == 200
        assert respuesta.context["form"].errors

    def test_edita_los_dias_de_anticipacion(self, cliente_logueado, descuento_expiracion):
        cliente_logueado.post(
            reverse(
                "descuentos:aplicar_editar_expiracion",
                args=[descuento_expiracion.pk],
            ),
            {
                "nombre": descuento_expiracion.nombre,
                "porcentaje": "25",
                "dias_anticipacion": "60",
            },
            **HTMX,
        )

        descuento_expiracion.refresh_from_db()

        assert descuento_expiracion.dias_anticipacion == 60
        assert descuento_expiracion.porcentaje == 25

    def test_eliminar_arrastra_los_lotes(self, cliente_logueado, descuento_expiracion, lote):
        """Un lote no significa nada fuera del descuento que lo agrupa."""
        cliente_logueado.post(
            reverse(
                "descuentos:aplicar_eliminar_expiracion",
                args=[descuento_expiracion.pk],
            ),
            **HTMX,
        )

        assert not DescuentoExpiracion.objects.filter(pk=descuento_expiracion.pk).exists()
        assert Lote.objects.count() == 0

    def test_eliminar_libera_el_producto(
        self, cliente_logueado, descuento_expiracion, producto_expirable
    ):
        """
        El producto queda disponible para recibir un descuento nuevo: es lo que
        permite corregir uno mal cargado sin quedarse sin opciones.
        """
        cliente_logueado.post(
            reverse(
                "descuentos:aplicar_eliminar_expiracion",
                args=[descuento_expiracion.pk],
            ),
            **HTMX,
        )

        from apps.descuentos.forms import buscar_productos_expirables

        assert len(buscar_productos_expirables("cemento")) == 1


class TestGestionDeLotes:
    def test_guarda_los_lotes(self, cliente_logueado, descuento_expiracion):
        lotes = json.dumps(
            [
                {"fecha": fecha_futura(10), "cantidad": 5},
                {"fecha": fecha_futura(40), "cantidad": 8},
            ]
        )

        respuesta = cliente_logueado.post(
            reverse("descuentos:aplicar_lotes", args=[descuento_expiracion.pk]),
            {"lotes": lotes},
            **HTMX,
        )

        assert respuesta.status_code == 204
        assert descuento_expiracion.lotes.count() == 2

    def test_reemplaza_los_existentes(self, cliente_logueado, descuento_expiracion, lote):
        nuevos = json.dumps([{"fecha": fecha_futura(50), "cantidad": 3}])

        cliente_logueado.post(
            reverse("descuentos:aplicar_lotes", args=[descuento_expiracion.pk]),
            {"lotes": nuevos},
            **HTMX,
        )

        assert descuento_expiracion.lotes.count() == 1
        assert descuento_expiracion.lotes.first().cantidad == 3

    def test_vaciar_la_lista_desactiva_el_descuento(
        self, cliente_logueado, descuento_expiracion, lote
    ):
        cliente_logueado.post(
            reverse("descuentos:aplicar_lotes", args=[descuento_expiracion.pk]),
            {"lotes": ""},
            **HTMX,
        )

        assert descuento_expiracion.lotes.count() == 0
        assert descuento_expiracion.activo is False

    def test_rechaza_superar_el_stock(self, cliente_logueado, descuento_expiracion):
        """El producto tiene 30 unidades."""
        excesivo = json.dumps([{"fecha": fecha_futura(10), "cantidad": 100}])

        respuesta = cliente_logueado.post(
            reverse("descuentos:aplicar_lotes", args=[descuento_expiracion.pk]),
            {"lotes": excesivo},
            **HTMX,
        )

        assert respuesta.status_code == 200
        assert descuento_expiracion.lotes.count() == 0

    def test_la_confirmacion_no_guarda(self, cliente_logueado, descuento_expiracion):
        """El paso intermedio solo pregunta: no debe tener efecto."""
        lotes = json.dumps([{"fecha": fecha_futura(10), "cantidad": 5}])

        cliente_logueado.post(
            reverse("descuentos:confirmar_lotes", args=[descuento_expiracion.pk]),
            {"lotes": lotes},
            **HTMX,
        )

        assert descuento_expiracion.lotes.count() == 0

    def test_limpia_los_vencidos_al_abrir(self, cliente_logueado, descuento_expiracion):
        """
        Dejarlos a la vista invitaría a operar sobre mercadería que ya debería
        haberse retirado del estante.
        """
        Lote.objects.create(
            descuento=descuento_expiracion,
            fecha_expiracion=date.today() - timedelta(days=1),
            cantidad=5,
        )

        cliente_logueado.get(
            reverse("descuentos:gestionar_lotes", args=[descuento_expiracion.pk]),
            **HTMX,
        )

        assert descuento_expiracion.lotes.count() == 0


# ############################################################################
# BUSCADORES
# ############################################################################


class TestBuscadores:
    def test_el_buscador_general_no_filtra_por_vencimiento(self, cliente_logueado, producto):
        """
        El descuento normal se aplica a cualquier producto, expire o no.
        """
        respuesta = cliente_logueado.get(
            reverse("descuentos:buscar_producto_descuento"),
            {"busqueda": "martillo"},
            **HTMX,
        )

        assert producto.nombre in respuesta.content.decode()

    def test_el_buscador_de_expirables_excluye_los_que_no_vencen(self, cliente_logueado, producto):
        """
        Son vistas separadas justamente porque el conjunto de candidatos es
        distinto. Compartirla obligaría a pasar el filtro como parámetro, y un
        parámetro de la URL puede alterarse.
        """
        respuesta = cliente_logueado.get(
            reverse("descuentos:buscar_producto_expirable"),
            {"busqueda": "martillo"},
            **HTMX,
        )

        assert producto.nombre not in respuesta.content.decode()

    def test_el_buscador_de_expirables_excluye_los_ya_asignados(
        self, cliente_logueado, producto_expirable, descuento_expiracion
    ):
        respuesta = cliente_logueado.get(
            reverse("descuentos:buscar_producto_expirable"),
            {"busqueda": "cemento"},
            **HTMX,
        )

        assert producto_expirable.nombre not in respuesta.content.decode()
