"""
Pruebas de la pantalla del inventario: consulta, filtros y búsqueda (RF-05,
CU-15 a CU-22) — Gestión Gama.

Pruebas de integración y funcionales: cada una pide la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página) y la lista de productos que la pantalla muestra.

Fuentes: RF-05, RF-03, CU-08 (postcondición), CU-15 a CU-22 y las decisiones del
autor D-90 a D-100.

Del código existente se toman los nombres de la URL (inventario), de los
parámetros de los filtros (tipo, marca, modelo, categoria, tamano, estado, q,
campo, page) y de los datos que la pantalla entrega a la plantilla (productos,
total_resultados, categorias, marcas, modelos, tamanos, estados). Los nuevos
(subcategoria, subcategoria_2, subcategorias, subcategorias_2) son los acordados
(D-96).

Los permisos no se simulan: se usan usuarios con distintos roles (D-100). El
empleado tiene el permiso de ver el inventario; "cajero" representa un rol futuro
sin ese permiso.
"""

import re
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import Categoria, Marca, Modelo, ProductoEmpaquetado, Tamano
from apps.ventas.models import OrdenPago
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

URL = "inventario:inventario"


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, **filtros):
    return cliente.get(reverse(URL), filtros)


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def codigos(respuesta):
    """Códigos de los productos que muestra la pantalla (la página actual)."""
    return {producto.cod_producto for producto in respuesta.context["productos"]}


def dar_de_baja_sin_validar(objeto):
    type(objeto).objects.filter(pk=objeto.pk).update(baja=True)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo. Sin contraseña: la sesión se inicia directamente."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado."""
    client.force_login(usuario)
    return client


@pytest.fixture
def cliente_sin_permiso(db):
    """
    Cliente con una sesión iniciada por un rol sin el permiso de ver el inventario.
    Es un cliente aparte, para no pisar la sesión del empleado cuando una prueba
    usa los dos.
    """
    otro = Client()
    otro.force_login(
        crear_usuario(
            roles=[rol_sin_permiso("inventario.ver_inventario")], correo_usuario="cajero@gama.com"
        )
    )
    return otro


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def catalogo(formula):
    """
    Inventario de prueba (fórmula vigente: IVA 21 % y ganancia 103 %, factor 2,24).

    Categorías: Herramientas > Manuales > Martillos; Herramientas > Neumáticas (sin
    productos); Herramientas > Eléctricas (dada de baja); Pinturas; Viejas (dada de baja).
    Marcas: Bahco, Stanley, Vieja (dada de baja). Modelos: B640, X100, Z900 (dado de baja).
    Tamaños: Chico, Grande, Gigante (dado de baja).

    Código   Nombre               Categoría     Marca    Modelo Tamaño Stock/umbral Estado
    TOR001   Tornillo             Herramientas  Bahco    B640   Chico  40/10        Stock ideal
    TOR001F  Tornillo - a granel  (de TOR001)   Bahco    B640   Chico  0            Sin stock
    MAR001   Martillo carpintero  Martillos     Stanley  X100   Grande 5/10         Stock bajo
    PIN001   Pintura latex        Pinturas      Bahco    X100   Chico  0/10         Sin stock
    MAN001   Destornillador       Manuales      Stanley  B640   Grande 50/10        Stock ideal
    BAJ001   (dado de baja)       Herramientas  Bahco    B640   Chico  40/10        —

    MAR001 tiene cantidad de reposición 37.
    """
    herramientas = Categoria.objects.create(nombre="Herramientas")
    manuales = Categoria.objects.create(nombre="Manuales", padre=herramientas)
    martillos = Categoria.objects.create(nombre="Martillos", padre=manuales)
    neumaticas = Categoria.objects.create(nombre="Neumáticas", padre=herramientas)
    electricas = Categoria.objects.create(nombre="Eléctricas", padre=herramientas)
    pinturas = Categoria.objects.create(nombre="Pinturas")
    viejas = Categoria.objects.create(nombre="Viejas")
    bahco, stanley = Marca.objects.create(nombre="Bahco"), Marca.objects.create(nombre="Stanley")
    vieja = Marca.objects.create(nombre="Vieja")
    b640, x100 = Modelo.objects.create(nombre="B640"), Modelo.objects.create(nombre="X100")
    z900 = Modelo.objects.create(nombre="Z900")
    chico, grande = Tamano.objects.create(nombre="Chico"), Tamano.objects.create(nombre="Grande")
    gigante = Tamano.objects.create(nombre="Gigante")

    def crear(
        codigo, nombre, categoria, marca, modelo, tamano, stock, es_fraccionable=False, **extra
    ):
        return ProductoEmpaquetado.crear(
            nombre=nombre,
            cod_producto=codigo,
            categoria=categoria,
            marca=marca,
            modelo=modelo,
            tamano=tamano,
            tipo_medicion="Unidades",
            cant_paquete=Decimal("100"),
            es_fraccionable=es_fraccionable,
            es_expirable=False,
            precio_compra=Decimal("1000.00"),
            cant_stock=Decimal(stock),
            umbral_minimo=10,
            **extra,
        )

    crear(
        "TOR001",
        "Tornillo",
        herramientas,
        bahco,
        b640,
        chico,
        "40",
        es_fraccionable=True,
        cod_fraccionable="TOR001F",
    )
    crear(
        "MAR001", "Martillo carpintero", martillos, stanley, x100, grande, "5", cant_reposicion=37
    )
    crear("PIN001", "Pintura latex", pinturas, bahco, x100, chico, "0")
    crear("MAN001", "Destornillador", manuales, stanley, b640, grande, "50")
    dar_de_baja_sin_validar(
        crear("BAJ001", "Producto dado de baja", herramientas, bahco, b640, chico, "40")
    )
    for objeto in (electricas, viejas, vieja, z900, gigante):
        dar_de_baja_sin_validar(objeto)
    return {
        "herramientas": herramientas,
        "manuales": manuales,
        "martillos": martillos,
        "neumaticas": neumaticas,
        "electricas": electricas,
        "pinturas": pinturas,
        "viejas": viejas,
        "bahco": bahco,
        "stanley": stanley,
        "vieja": vieja,
        "b640": b640,
        "x100": x100,
        "z900": z900,
        "chico": chico,
        "grande": grande,
        "gigante": gigante,
    }


ACTIVOS = {"TOR001", "TOR001F", "MAR001", "PIN001", "MAN001"}


# ############################################################################
# 7. ACCESO A LA PANTALLA DEL INVENTARIO — RF-05, RF-20, RF-21, D-90
# ############################################################################


class TestAccesoInventario:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db):
        """[CP-152]"""
        respuesta = client.get(reverse(URL))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_ver_el_inventario(self, cliente_sin_permiso, catalogo):
        """[CP-154]"""
        contenido = pagina(cliente_sin_permiso.get(reverse(URL)))

        assert "no tiene acceso" in contenido
        assert "tor001" not in contenido and "martillo carpintero" not in contenido

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_del_menu_segun_el_permiso(self, cliente, cliente_sin_permiso, con_permiso):
        """[CP-155]"""
        cliente_usado = cliente if con_permiso else cliente_sin_permiso

        contenido = pagina(cliente_usado.get(reverse(URL)))

        assert ('data-etiqueta="inventario"' in contenido) is con_permiso


# ############################################################################
# 8. LISTA DEL INVENTARIO — RF-05, RF-03, D-92, D-93
# ############################################################################


class TestListaInventario:
    def test_muestra_todos_los_productos_activos(self, cliente, catalogo):
        """[CP-156]"""
        respuesta = pedir(cliente)

        assert codigos(respuesta) == ACTIVOS
        assert respuesta.context["total_resultados"] == 5
        assert "baj001" not in pagina(respuesta)

    def test_datos_de_cada_producto(self, cliente, catalogo):
        """[CP-157]"""
        # Se pide solo la tabla (como al filtrar desde la pantalla): la página completa
        # también tiene la marca, el modelo, el tamaño y el estado en las opciones de
        # los filtros, y no permitiría saber si la tabla los muestra.
        contenido = pagina(
            cliente.get(reverse(URL), {"q": "Martillo", "campo": "nombre"}, HTTP_HX_REQUEST="true")
        )

        for dato in ("mar001", "martillo carpintero", "stanley", "x100", "grande", "martillos"):
            assert dato in contenido
        assert "2.240,00" in contenido  # precio: 1000 × 2,24
        # Stock: un elemento de la tabla cuyo contenido es exactamente 5 (no un "5"
        # dentro de otro número).
        assert ">5<" in contenido.replace(" ", "").replace("\n", "")
        assert "stock bajo" in contenido  # estado de stock
        assert "37" in contenido  # cantidad de reposición

    def test_paginacion_y_total(self, cliente, datos_paquete):
        """[CP-158]"""
        for numero in range(1, 17):
            ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete, cod_producto=f"P{numero:03d}", nombre=f"Producto {numero:02d}"
                )
            )

        primera, segunda = pedir(cliente), pedir(cliente, page=2)

        assert len(codigos(primera)) == 15
        assert len(codigos(segunda)) == 1
        assert codigos(primera) | codigos(segunda) == {f"P{n:03d}" for n in range(1, 17)}
        assert primera.context["total_resultados"] == 16
        assert "16" in pagina(primera)


# ############################################################################
# 9. FILTROS Y BÚSQUEDA — CU-15 a CU-22, D-95 a D-99
# ############################################################################


class TestFiltrosInventario:
    @pytest.mark.parametrize(
        "tipo, esperados",
        [
            ("Empaquetado", {"TOR001", "MAR001", "PIN001", "MAN001"}),
            ("Fraccionado", {"TOR001F"}),
            (None, ACTIVOS),
        ],
    )
    def test_filtrar_por_tipo(self, cliente, catalogo, tipo, esperados):
        """[CP-159]"""
        filtros = {"tipo": tipo} if tipo else {}

        assert codigos(pedir(cliente, **filtros)) == esperados

    @pytest.mark.parametrize(
        "categoria, esperados",
        [
            ("herramientas", {"TOR001", "TOR001F", "MAN001", "MAR001"}),
            ("pinturas", {"PIN001"}),
        ],
    )
    def test_filtrar_por_categoria_incluye_sus_subcategorias(
        self, cliente, catalogo, categoria, esperados
    ):
        """[CP-160]"""
        respuesta = pedir(cliente, categoria=catalogo[categoria].pk)

        assert codigos(respuesta) == esperados

    @pytest.mark.parametrize(
        "subcategoria_2, esperados",
        [(None, {"MAN001", "MAR001"}), ("martillos", {"MAR001"})],
    )
    def test_filtrar_por_subcategoria(self, cliente, catalogo, subcategoria_2, esperados):
        """[CP-161]"""
        filtros = {
            "categoria": catalogo["herramientas"].pk,
            "subcategoria": catalogo["manuales"].pk,
        }
        if subcategoria_2:
            filtros["subcategoria_2"] = catalogo[subcategoria_2].pk

        assert codigos(pedir(cliente, **filtros)) == esperados

    def test_opciones_de_subcategoria_en_cascada(self, cliente, catalogo):
        """[CP-162]"""
        sin_categoria = pedir(cliente)
        con_categoria = pedir(cliente, categoria=catalogo["herramientas"].pk)
        con_subcategoria = pedir(
            cliente, categoria=catalogo["herramientas"].pk, subcategoria=catalogo["manuales"].pk
        )

        assert list(sin_categoria.context["subcategorias"]) == []
        assert list(sin_categoria.context["subcategorias_2"]) == []
        assert set(con_categoria.context["subcategorias"]) == {
            catalogo["manuales"],
            catalogo["neumaticas"],
        }
        assert list(con_categoria.context["subcategorias_2"]) == []
        assert list(con_subcategoria.context["subcategorias_2"]) == [catalogo["martillos"]]

    def test_filtrar_por_modelo(self, cliente, catalogo):
        """[CP-163]"""
        assert codigos(pedir(cliente, modelo=catalogo["x100"].pk)) == {"MAR001", "PIN001"}

    def test_filtrar_por_tamano(self, cliente, catalogo):
        """[CP-164]"""
        assert codigos(pedir(cliente, tamano=catalogo["grande"].pk)) == {"MAR001", "MAN001"}

    def test_filtrar_por_marca(self, cliente, catalogo):
        """[CP-165]"""
        respuesta = pedir(cliente, marca=catalogo["bahco"].pk)

        assert codigos(respuesta) == {"TOR001", "TOR001F", "PIN001"}

    @pytest.mark.parametrize(
        "estado, esperados",
        [
            ("Sin stock", {"PIN001", "TOR001F"}),
            ("Stock bajo", {"MAR001"}),
            ("Stock ideal", {"TOR001", "MAN001"}),
        ],
    )
    def test_filtrar_por_estado_de_stock(self, cliente, catalogo, estado, esperados):
        """[CP-166]"""
        assert codigos(pedir(cliente, estado=estado)) == esperados

    @pytest.mark.parametrize(
        "texto, esperados",
        [
            ("TORNI", {"TOR001", "TOR001F", "MAN001"}),
            ("martillo", {"MAR001"}),
            ("", ACTIVOS),
            ("xyz", set()),
            ("  martillo  ", {"MAR001"}),  # sin los espacios de los extremos
        ],
    )
    def test_buscar_por_nombre(self, cliente, catalogo, texto, esperados):
        """[CP-167]"""
        assert codigos(pedir(cliente, q=texto, campo="nombre")) == esperados

    @pytest.mark.parametrize(
        "texto, esperados",
        [
            ("tor001", {"TOR001", "TOR001F"}),
            ("R00", {"TOR001", "TOR001F", "MAR001"}),
            ("", ACTIVOS),
            ("Tornillo", set()),
        ],
    )
    def test_buscar_por_codigo(self, cliente, catalogo, texto, esperados):
        """[CP-168]"""
        assert codigos(pedir(cliente, q=texto, campo="codigo")) == esperados

    @pytest.mark.parametrize(
        "filtros, esperados",
        [
            ({"tipo": "Empaquetado", "marca": "bahco", "q": "pint", "campo": "nombre"}, {"PIN001"}),
            ({"tipo": "Fraccionado", "categoria": "herramientas"}, {"TOR001F"}),
            ({"marca": "stanley", "estado": "Stock ideal"}, {"MAN001"}),
            ({"categoria": "pinturas", "q": "tor", "campo": "codigo"}, set()),
        ],
    )
    def test_los_filtros_se_combinan(self, cliente, catalogo, filtros, esperados):
        """[CP-169]"""
        parametros = {
            clave: catalogo[valor].pk if clave in ("marca", "categoria") else valor
            for clave, valor in filtros.items()
        }

        assert codigos(pedir(cliente, **parametros)) == esperados

    def test_total_de_resultados_con_filtros(self, cliente, catalogo):
        """[CP-170]"""
        respuesta = pedir(cliente, marca=catalogo["bahco"].pk)

        assert respuesta.context["total_resultados"] == 3

    def test_opciones_de_los_filtros_solo_activas(self, cliente, catalogo):
        """[CP-171]"""
        contexto = pedir(cliente).context

        assert set(contexto["categorias"]) == {catalogo["herramientas"], catalogo["pinturas"]}
        assert set(contexto["marcas"]) == {catalogo["bahco"], catalogo["stanley"]}
        assert set(contexto["modelos"]) == {catalogo["b640"], catalogo["x100"]}
        assert set(contexto["tamanos"]) == {catalogo["chico"], catalogo["grande"]}
        estados = {valor for valor, _ in contexto["estados"]}
        assert estados == {"Sin stock", "Stock bajo", "Stock ideal"}

    def test_al_filtrar_se_actualizan_las_opciones_de_subcategoria(self, cliente, catalogo):
        """[CP-172]"""
        respuesta = cliente.get(
            reverse(URL), {"categoria": catalogo["herramientas"].pk}, HTTP_HX_REQUEST="true"
        )

        contenido = pagina(respuesta)
        assert "neumáticas" in contenido  # sin productos: solo aparece en el desplegable
        assert "eléctricas" not in contenido  # dada de baja: no se ofrece
        assert codigos(respuesta) == {"TOR001", "TOR001F", "MAN001", "MAR001"}

    @pytest.mark.parametrize(
        "filtros, esperados",
        [
            ({"categoria": "pinturas", "subcategoria": "manuales"}, {"PIN001"}),
            (
                {
                    "categoria": "herramientas",
                    "subcategoria": "neumaticas",
                    "subcategoria_2": "martillos",
                },
                set(),
            ),
            ({"subcategoria": "manuales"}, ACTIVOS),
        ],
    )
    def test_subcategoria_que_no_corresponde_se_descarta(
        self, cliente, catalogo, filtros, esperados
    ):
        """[CP-174]"""
        parametros = {clave: catalogo[valor].pk for clave, valor in filtros.items()}

        assert codigos(pedir(cliente, **parametros)) == esperados

    @pytest.mark.parametrize(
        "filtros, esperados",
        [
            ({"categoria": "viejas"}, ACTIVOS),
            (
                {"categoria": "herramientas", "subcategoria": "electricas"},
                {"TOR001", "TOR001F", "MAN001", "MAR001"},
            ),
            ({"marca": "vieja"}, ACTIVOS),
            ({"modelo": "z900"}, ACTIVOS),
            ({"tamano": "gigante"}, ACTIVOS),
        ],
    )
    def test_clasificacion_dada_de_baja_no_filtra(self, cliente, catalogo, filtros, esperados):
        """[CP-175]"""
        parametros = {clave: catalogo[valor].pk for clave, valor in filtros.items()}

        assert codigos(pedir(cliente, **parametros)) == esperados

    @pytest.mark.parametrize(
        "filtros, contador",
        [({"categoria": "herramientas"}, "4 productos"), ({"q": "martillo"}, "1 producto")],
    )
    def test_al_filtrar_se_reemplazan_los_desplegables_y_el_contador(
        self, cliente, catalogo, filtros, contador
    ):
        """[CP-176]"""
        parametros = {
            clave: catalogo[valor].pk if clave == "categoria" else valor
            for clave, valor in filtros.items()
        }

        contenido = pagina(cliente.get(reverse(URL), parametros, HTTP_HX_REQUEST="true"))

        # Los desplegables de categoría y el contador llegan marcados para que HTMX
        # reemplace, por su id, a los que ya están en la pantalla.
        assert re.search(r'id="filtro-categorias"[^>]*hx-swap-oob="true"', contenido)
        assert re.search(
            rf'id="contador-productos"[^>]*hx-swap-oob="true"[^>]*>\s*{contador}\s*<', contenido
        )

    def test_al_filtrar_se_reemplazan_marca_modelo_y_tamano(self, cliente, catalogo):
        """[CP-179]"""
        bahco = catalogo["bahco"]

        contenido = pagina(cliente.get(reverse(URL), {"marca": bahco.pk}, HTTP_HX_REQUEST="true"))

        # La grilla de marca, modelo, estado y tamaño llega marcada para que HTMX
        # reemplace, por su id, a la que ya está en la pantalla.
        assert re.search(r'id="filtro-atributos"[^>]*hx-swap-oob="true"', contenido)
        # Ofrece las activas (Stanley no está en ningún producto de la lista filtrada,
        # así que solo puede venir de las opciones) y no las dadas de baja.
        for clave in ("stanley", "x100", "grande"):
            opcion = rf'<option value="{catalogo[clave].pk}"[^>]*>{clave}<'
            assert re.search(opcion, contenido)
        for nombre in ("vieja", "z900", "gigante"):
            assert nombre not in contenido
        # Conserva la marca elegida.
        assert re.search(rf'<option value="{bahco.pk}"\s+selected>bahco<', contenido)

    def test_la_pantalla_vuelve_a_filtrar_cuando_cambian_las_clasificaciones(
        self, cliente, catalogo
    ):
        """[CP-180]"""
        contenido = pagina(pedir(cliente))

        # El formulario de filtros escucha el aviso que mandan el alta y la baja de
        # una clasificación, y entonces vuelve a pedir la lista con los filtros elegidos.
        formulario = re.search(r'<form[^>]*id="form-filtros"[^>]*>', contenido).group(0)
        assert re.search(r'hx-trigger="[^"]*clasificacionesactualizadas from:body', formulario)

    def test_las_consultas_no_se_anuncian(self, cliente, catalogo, anuncios):
        """[CP-173]"""
        pedir(cliente)
        pedir(cliente, marca=catalogo["bahco"].pk, q="tor", campo="codigo")

        assert anuncios == []


# ############################################################################
# 22. STOCK DE LAS ÓRDENES DE MERCADO PAGO VENCIDAS — CU-19, D-371, D-374
# ############################################################################


class TestStockDeLasOrdenesVencidas:
    def test_la_pantalla_vence_primero_las_ordenes(self, cliente, usuario, datos_paquete):
        """[CP-737]"""
        with (
            patch("apps.inventario.models.iniciar_reposicion_automatica"),
            freeze_time("2026-10-27 13:30:00") as reloj,  # 10:30 en la hora local
        ):
            tornillo = ProductoEmpaquetado.crear(**datos_paquete)
            orden = OrdenPago.crear(usuario, [(tornillo.cod_producto, Decimal("2"))], "")

            reloj.move_to("2026-10-27 13:34:00")
            antes = pedir(cliente)
            pendiente = OrdenPago.objects.get(pk=orden.pk).estado

            reloj.move_to("2026-10-27 13:36:00")
            despues = pedir(cliente)

        assert [p.cant_stock for p in antes.context["productos"]] == [38]
        assert pendiente == "Pendiente"
        assert [p.cant_stock for p in despues.context["productos"]] == [40]
        assert OrdenPago.objects.get(pk=orden.pk).estado == "Vencida"


# ############################################################################
# 23. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-418, D-419
# ############################################################################


class TestFiltrosAlterados:
    @pytest.mark.parametrize("filtros", [{"tipo": "xyz"}, {"estado": "xyz"}])
    def test_un_tipo_o_un_estado_desconocidos(self, cliente, catalogo, filtros):
        """[CP-824] paso 1"""
        respuesta = pedir(cliente, **filtros)

        assert respuesta.status_code == 200
        assert codigos(respuesta) == set()

    def test_un_campo_de_busqueda_desconocido(self, cliente, catalogo):
        """[CP-824] paso 2"""
        assert codigos(pedir(cliente, q="martillo", campo="otro")) == {"MAR001"}

    @pytest.mark.parametrize("filtros", [{"marca": "abc"}, {"categoria": "abc"}])
    def test_una_clasificacion_que_no_es_un_numero(self, cliente, catalogo, filtros):
        """[CP-824] paso 3"""
        assert codigos(pedir(cliente, **filtros)) == ACTIVOS

    @pytest.mark.parametrize(
        "filtros, esperados",
        [
            # La búsqueda no se puede validar: no restringe, y se conserva la marca.
            ({"q": "mar\x00tillo", "campo": "nombre", "marca": "stanley"}, {"MAR001", "MAN001"}),
            ({"tipo": "Frac\x00cionado"}, ACTIVOS),
            ({"estado": "Sin\x00 stock"}, ACTIVOS),
            ({"marca": "bahco\x00"}, ACTIVOS),
            ({"categoria": "pinturas\x00"}, ACTIVOS),
            # El campo no se puede validar: busca por nombre.
            ({"q": "tor001", "campo": "cod\x00igo"}, set()),
        ],
    )
    def test_un_filtro_que_no_se_puede_validar(self, cliente, catalogo, filtros, esperados):
        """[CP-824] paso 4"""
        parametros = {}
        for clave, valor in filtros.items():
            if clave in ("marca", "categoria"):
                # La clasificación por su id, con el carácter nulo si lo lleva.
                nombre, nulo, _ = valor.partition("\x00")
                valor = f"{catalogo[nombre].pk}{nulo}"
            parametros[clave] = valor

        respuesta = pedir(cliente, **parametros)

        assert respuesta.status_code == 200
        assert codigos(respuesta) == esperados

    def test_los_enlaces_de_las_paginas_llevan_los_filtros_validados(self, cliente, datos_paquete):
        """[CP-824] paso 5"""
        for numero in range(1, 17):
            ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete, cod_producto=f"P{numero:03d}", nombre=f"Producto {numero:02d}"
                )
            )

        categoria = datos_paquete["categoria"]

        respuesta = pedir(cliente, tipo="Empaquetado", categoria=categoria.pk, marca="abc")

        assert len(codigos(respuesta)) == 15
        enlaces = re.findall(r'href="([^"]*page=2[^"]*)"', pagina(respuesta))
        assert enlaces
        assert all("tipo=empaquetado" in enlace for enlace in enlaces)
        assert all(f"categoria={categoria.pk}" in enlace for enlace in enlaces)
        assert not any("marca" in enlace for enlace in enlaces)
