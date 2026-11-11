"""
Pruebas de las pantallas de clasificaciones (CU-07 a CU-14) — Gestión Gama.

Pruebas de integración y funcionales: cada una pide la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-07 a CU-14, sus DSS, los contratos CO-09 a CO-24, los DSD de CO-10 a
CO-24, RF-20, RF-21, RNF-10 y las decisiones del autor D-79 a D-89.

Del código existente se toman solo los nombres de las URL que ya existen
(gestionar_clasificaciones, crear_clasificacion) y los dos datos que la pantalla
entrega a la plantilla: el formulario ("form") y la lista de clasificaciones que
muestra ("items") (D-89). Las URL de la baja son las acordadas (D-86).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "éxito"            la operación se realizó (CU-07 a CU-14, paso de éxito)
  "no tiene acceso"  falta el permiso de la operación (D-85)
  "no existe"        la clasificación no existe o ya está dada de baja (DSD, D-87)
  "no se pudo"       falla inesperada (D-88)
Qué clasificaciones muestra la lista se verifica con "items" y el atributo "baja"
de cada una: la lista solo muestra las activas (CU-08 paso 5).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos (DEP-08): tiene_permiso, donde lo usan las vistas;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import Categoria, Marca, Modelo, ProductoEmpaquetado, Tamano
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

TIENE_PERMISO = "apps.inventario.views.clasificaciones.tiene_permiso"  # DEP-08

MODELOS = {"categoria": Categoria, "marca": Marca, "modelo": Modelo, "tamano": Tamano}
NOMBRES = {"categoria": "categoría", "marca": "marca", "modelo": "modelo", "tamano": "tamaño"}
TIPOS = list(MODELOS)


# ---------------------------------------------------------------------------- ayudas


def url_lista(tipo):
    return reverse("inventario:gestionar_clasificaciones", args=[tipo])


def url_alta(tipo):
    return reverse("inventario:crear_clasificacion", args=[tipo])


def url_solicitar_baja(tipo, pk):
    return reverse("inventario:solicitar_baja_clasificacion", args=[tipo, pk])


def url_confirmar_baja(tipo, pk):
    return reverse("inventario:confirmar_baja_clasificacion", args=[tipo, pk])


def crear(tipo, nombre, **datos):
    return MODELOS[tipo].objects.create(nombre=nombre, **datos)


def dar_de_baja_sin_validar(objeto):
    type(objeto).objects.filter(pk=objeto.pk).update(baja=True)


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas para buscar las frases clave."""
    assert respuesta.status_code == 200  # HTMX solo muestra las respuestas correctas
    return respuesta.content.decode().lower()


def lista(respuesta):
    """
    Clasificaciones que muestra la pantalla (D-89). Todas deben estar activas:
    las dadas de baja dejan de ofrecerse (CU-08 paso 5).
    """
    items = list(respuesta.context["items"])
    assert all(item.baja is False for item in items)
    return items


def errores(respuesta):
    """Campos con error del formulario de la pantalla (D-89)."""
    return set(respuesta.context["form"].errors)


def activas(tipo):
    return set(MODELOS[tipo].objects.filter(baja=False).values_list("nombre", flat=True))


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo. Sin contraseña: la sesión se inicia directamente."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada (precondición de CU-07 a CU-14)."""
    client.force_login(usuario)
    return client


@pytest.fixture(autouse=True)
def permisos():
    """Por defecto, el usuario tiene todos los permisos (DEP-08 simulado)."""
    with patch(TIENE_PERMISO, return_value=True) as simulado:
        yield simulado


@pytest.fixture
def anuncios():
    """Oyente de prueba en lugar del módulo de notificaciones (RNF-10, D-79)."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def oyente_que_falla():
    def oyente(sender, **datos):
        raise RuntimeError("falla del módulo de notificaciones")

    operacion_realizada.connect(oyente)
    yield
    operacion_realizada.disconnect(oyente)


# ############################################################################
# 3. ACCESO A LAS PANTALLAS DE CLASIFICACIONES — CU-07 a CU-14 (precondición),
#    RF-20, RF-21, D-80, D-85
# ############################################################################


class TestAccesoClasificaciones:
    @pytest.mark.parametrize("pedido", ["lista", "alta", "solicitar_baja", "confirmar_baja"])
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db, pedido):
        """[CP-134]"""
        marca = crear("marca", "Bahco")
        url, metodo = {
            "lista": (url_lista("marca"), client.get),
            "alta": (url_alta("marca"), client.post),
            "solicitar_baja": (url_solicitar_baja("marca", marca.pk), client.get),
            "confirmar_baja": (url_confirmar_baja("marca", marca.pk), client.post),
        }[pedido]

        respuesta = metodo(url, {"nombre": "Stanley"} if pedido == "alta" else {})

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))
        assert activas("marca") == {"Bahco"}

    @pytest.mark.parametrize("tipo", TIPOS)
    def test_la_lista_se_ve_sin_permisos(self, cliente, permisos, tipo):
        """[CP-135]"""
        permisos.return_value = False
        objeto = crear(tipo, "Existente")

        respuesta = cliente.get(url_lista(tipo))

        contenido = pagina(respuesta)
        assert lista(respuesta) == [objeto]
        assert url_solicitar_baja(tipo, objeto.pk).lower() in contenido  # el tacho se ve
        assert url_alta(tipo).lower() in contenido  # el "+" se ve
        assert "no tiene acceso" not in contenido

    @pytest.mark.parametrize("tipo", TIPOS)
    @pytest.mark.parametrize("pedido", ["alta", "solicitar_baja", "confirmar_baja"])
    def test_sin_el_permiso_de_la_operacion(
        self, cliente, usuario, permisos, anuncios, tipo, pedido
    ):
        """[CP-136]"""
        permisos.return_value = False
        objeto = crear(tipo, "Existente")
        url, metodo, permiso = {
            "alta": (url_alta(tipo), cliente.post, f"inventario.alta_{tipo}"),
            "solicitar_baja": (
                url_solicitar_baja(tipo, objeto.pk),
                cliente.get,
                f"inventario.baja_{tipo}",
            ),
            "confirmar_baja": (
                url_confirmar_baja(tipo, objeto.pk),
                cliente.post,
                f"inventario.baja_{tipo}",
            ),
        }[pedido]

        contenido = pagina(metodo(url, {"nombre": "Nueva"} if pedido == "alta" else {}))

        assert "no tiene acceso" in contenido
        assert url_confirmar_baja(tipo, objeto.pk).lower() not in contenido
        permisos.assert_any_call(usuario, permiso)
        assert activas(tipo) == {"Existente"}
        assert anuncios == []


# ############################################################################
# 4. ALTA DE CLASIFICACIONES — CU-07, CU-09, CU-11, CU-13; CO-09, CO-10, CO-13,
#    CO-14, CO-17, CO-18, CO-21, CO-22
# ############################################################################


class TestAltaClasificaciones:
    @pytest.mark.parametrize("tipo", TIPOS)
    def test_presenta_las_clasificaciones_activas(self, cliente, tipo):
        """[CP-137]"""
        alfa, beta = crear(tipo, "Alfa"), crear(tipo, "Beta")
        baja = crear(tipo, "Dada de baja")
        dar_de_baja_sin_validar(baja)

        respuesta = cliente.get(url_lista(tipo))

        assert set(lista(respuesta)) == {alfa, beta}
        assert "dada de baja" not in pagina(respuesta)
        assert "nombre" in respuesta.context["form"].fields

    def test_la_categoria_padre_se_elige_entre_las_activas(self, cliente):
        """[CP-138]"""
        raiz = crear("categoria", "Herramientas")
        sub = crear("categoria", "Manuales", padre=raiz)
        dar_de_baja_sin_validar(crear("categoria", "Pinturas"))

        respuesta = cliente.get(url_lista("categoria"))

        padre = respuesta.context["form"].fields["padre"]
        assert set(padre.queryset) == {raiz, sub}
        assert padre.required is False
        assert "pinturas" not in pagina(respuesta)

    @pytest.mark.parametrize("tipo", TIPOS)
    def test_alta_valida(self, cliente, usuario, anuncios, tipo):
        """[CP-139]"""
        respuesta = cliente.post(url_alta(tipo), {"nombre": "Nueva"})

        nueva = MODELOS[tipo].objects.get(nombre="Nueva")
        assert nueva.baja is False
        assert nueva in lista(respuesta)
        assert "éxito" in pagina(respuesta)
        # El mensaje nombra la nueva entre comillas (en el HTML, &quot;).
        assert "&quot;nueva&quot;" in pagina(respuesta)
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": f"Alta de {NOMBRES[tipo]}",
                "detalle": "Nueva",
                "exito": True,
                "error": None,
            }
        ]

    @pytest.mark.parametrize("tipo", TIPOS)
    @pytest.mark.parametrize("nombre", ["", "   ", "x" * 31, "PINTURAS"])
    def test_nombre_invalido(self, cliente, anuncios, tipo, nombre):
        """[CP-140]"""
        crear(tipo, "Pinturas")

        respuesta = cliente.post(url_alta(tipo), {"nombre": nombre})

        assert "éxito" not in pagina(respuesta)
        assert "nombre" in errores(respuesta)
        assert activas(tipo) == {"Pinturas"} and MODELOS[tipo].objects.count() == 1
        assert anuncios == []

    def test_alta_de_una_subcategoria(self, cliente, anuncios):
        """[CP-141]"""
        raiz = crear("categoria", "Herramientas")

        contenido = pagina(
            cliente.post(url_alta("categoria"), {"nombre": "Manuales", "padre": raiz.pk})
        )

        nueva = Categoria.objects.get(nombre="Manuales")
        assert nueva.padre == raiz
        assert "éxito" in contenido
        assert len(anuncios) == 1 and anuncios[0]["exito"] is True

    @pytest.mark.parametrize(
        "caso, campo",
        [
            ("igual_al_padre", "nombre"),
            ("hermana_repetida", "nombre"),
            ("tercer_nivel", "padre"),
            ("padre_dado_de_baja", "padre"),
            ("padre_inexistente", "padre"),
        ],
    )
    def test_subcategoria_invalida(self, cliente, anuncios, caso, campo):
        """[CP-142]"""
        raiz = crear("categoria", "Herramientas")
        sub = crear("categoria", "Manuales", padre=raiz)
        subsub = crear("categoria", "Martillos", padre=sub)
        baja = crear("categoria", "Pinturas")
        dar_de_baja_sin_validar(baja)
        nombre, padre = {
            "igual_al_padre": ("HERRAMIENTAS", raiz.pk),
            "hermana_repetida": ("manuales", raiz.pk),
            "tercer_nivel": ("Carpintero", subsub.pk),
            "padre_dado_de_baja": ("Látex", baja.pk),
            "padre_inexistente": ("Látex", 999999),
        }[caso]
        antes = set(Categoria.objects.values_list("pk", flat=True))

        respuesta = cliente.post(url_alta("categoria"), {"nombre": nombre, "padre": padre})

        assert "éxito" not in pagina(respuesta)
        assert campo in errores(respuesta)
        assert set(Categoria.objects.values_list("pk", flat=True)) == antes
        assert anuncios == []

    @pytest.mark.parametrize("tipo", TIPOS)
    def test_falla_inesperada_en_el_alta(self, cliente, usuario, anuncios, tipo):
        """[CP-143]"""
        existente = crear(tipo, "Existente")

        with patch.object(MODELOS[tipo], "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = cliente.post(url_alta(tipo), {"nombre": "Nueva"})

        assert "no se pudo" in pagina(respuesta)
        assert lista(respuesta) == [existente]  # la lista queda como estaba
        assert activas(tipo) == {"Existente"}
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": f"Alta de {NOMBRES[tipo]}",
                "detalle": "Nueva",
                "exito": False,
                "error": "conexión perdida",
            }
        ]


# ############################################################################
# 5. BAJA DE CLASIFICACIONES — CU-08, CU-10, CU-12, CU-14; CO-11, CO-12, CO-15,
#    CO-16, CO-19, CO-20, CO-23, CO-24; D-14, D-17, D-81, D-86, D-87
# ############################################################################


class TestBajaClasificaciones:
    @pytest.mark.parametrize("tipo", TIPOS)
    def test_solicitar_baja_pide_confirmacion(self, cliente, anuncios, tipo):
        """[CP-144]"""
        objeto = crear(tipo, "Sin uso")

        contenido = pagina(cliente.get(url_solicitar_baja(tipo, objeto.pk)))

        assert "sin uso" in contenido
        assert url_confirmar_baja(tipo, objeto.pk).lower() in contenido
        assert activas(tipo) == {"Sin uso"}
        assert anuncios == []

    @pytest.mark.parametrize("tipo", TIPOS)
    def test_solicitar_baja_con_productos_activos(self, cliente, anuncios, datos_paquete, tipo):
        """[CP-145]"""
        en_uso = datos_paquete[tipo]
        ProductoEmpaquetado.crear(**datos_paquete)
        dado_de_baja = ProductoEmpaquetado.crear(**dict(datos_paquete, cod_producto="TOR002"))
        dar_de_baja_sin_validar(dado_de_baja)

        contenido = pagina(cliente.get(url_solicitar_baja(tipo, en_uso.pk)))

        assert "tor001" in contenido and "caja de tornillos 6x40" in contenido
        assert "tor002" not in contenido
        assert url_confirmar_baja(tipo, en_uso.pk).lower() not in contenido
        en_uso.refresh_from_db()
        assert en_uso.baja is False
        assert anuncios == []

    def test_solicitar_baja_de_una_categoria_con_subcategorias(self, cliente, anuncios):
        """[CP-146]"""
        raiz = crear("categoria", "Herramientas")
        crear("categoria", "Manuales", padre=raiz)
        dar_de_baja_sin_validar(crear("categoria", "Eléctricas", padre=raiz))

        contenido = pagina(cliente.get(url_solicitar_baja("categoria", raiz.pk)))

        assert "manuales" in contenido and "eléctricas" not in contenido
        assert url_confirmar_baja("categoria", raiz.pk).lower() not in contenido
        raiz.refresh_from_db()
        assert raiz.baja is False
        assert anuncios == []

    @pytest.mark.parametrize("tipo", TIPOS)
    def test_confirmar_baja(self, cliente, usuario, anuncios, tipo):
        """[CP-147]"""
        objeto = crear(tipo, "Sin uso")
        otro = crear(tipo, "Otro")

        respuesta = cliente.post(url_confirmar_baja(tipo, objeto.pk))

        objeto.refresh_from_db()
        assert objeto.baja is True  # baja lógica: el registro se conserva
        assert "éxito" in pagina(respuesta)
        # El mensaje nombra la dada de baja entre comillas (en el HTML, &quot;).
        assert "&quot;sin uso&quot;" in pagina(respuesta)
        assert lista(respuesta) == [otro]
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": f"Baja de {NOMBRES[tipo]}",
                "detalle": "Sin uso",
                "exito": True,
                "error": None,
            }
        ]

    def test_confirmar_baja_cuando_se_asigno_un_producto(self, cliente, anuncios, datos_paquete):
        """[CP-148]"""
        marca = datos_paquete["marca"]
        cliente.get(url_solicitar_baja("marca", marca.pk))
        ProductoEmpaquetado.crear(**datos_paquete)  # otro usuario la asigna mientras tanto

        contenido = pagina(cliente.post(url_confirmar_baja("marca", marca.pk)))

        assert "tor001" in contenido
        assert "éxito" not in contenido
        marca.refresh_from_db()
        assert marca.baja is False
        assert anuncios == []

    @pytest.mark.parametrize("situacion", ["inexistente", "dada_de_baja"])
    @pytest.mark.parametrize("pedido", ["solicitar_baja", "confirmar_baja"])
    def test_clasificacion_inexistente_o_dada_de_baja(self, cliente, anuncios, situacion, pedido):
        """[CP-149]"""
        otra = crear("marca", "Stanley")
        marca = crear("marca", "Bahco")
        if situacion == "dada_de_baja":
            dar_de_baja_sin_validar(marca)
        pk = marca.pk if situacion == "dada_de_baja" else 999999

        if pedido == "solicitar_baja":
            respuesta = cliente.get(url_solicitar_baja("marca", pk))
        else:
            respuesta = cliente.post(url_confirmar_baja("marca", pk))

        contenido = pagina(respuesta)
        assert "no existe" in contenido
        # vuelve a la lista: "Bahco" solo sigue en ella si estaba activa (caso inexistente)
        assert set(lista(respuesta)) == ({otra} if situacion == "dada_de_baja" else {otra, marca})
        assert url_confirmar_baja("marca", pk).lower() not in contenido
        assert anuncios == []

    @pytest.mark.parametrize("tipo", TIPOS)
    def test_falla_inesperada_en_la_baja(self, cliente, usuario, anuncios, tipo):
        """[CP-150]"""
        objeto = crear(tipo, "Sin uso")

        with patch.object(MODELOS[tipo], "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = cliente.post(url_confirmar_baja(tipo, objeto.pk))

        assert "no se pudo" in pagina(respuesta)
        assert lista(respuesta) == [objeto]  # la lista queda como estaba
        objeto.refresh_from_db()
        assert objeto.baja is False
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": f"Baja de {NOMBRES[tipo]}",
                "detalle": "Sin uso",
                "exito": False,
                "error": "conexión perdida",
            }
        ]


# ############################################################################
# 6. NOTIFICACIONES — RNF-10, D-79
# ############################################################################


class TestNotificacionDeClasificaciones:
    @pytest.mark.parametrize("operacion", ["alta", "baja"])
    def test_si_falla_la_notificacion_la_operacion_se_mantiene(
        self, cliente, oyente_que_falla, operacion
    ):
        """[CP-151]"""
        if operacion == "alta":
            contenido = pagina(cliente.post(url_alta("marca"), {"nombre": "Stanley"}))
            assert activas("marca") == {"Stanley"}
        else:
            marca = crear("marca", "Bahco")
            contenido = pagina(cliente.post(url_confirmar_baja("marca", marca.pk)))
            assert activas("marca") == set()

        assert "éxito" in contenido


# ############################################################################
# 10. LOS FILTROS SE ACTUALIZAN SIN RECARGAR — D-103
# ############################################################################


class TestAvisoDeClasificacionesActualizadas:
    @pytest.mark.parametrize("tipo", TIPOS)
    @pytest.mark.parametrize("operacion", ["alta", "baja"])
    def test_alta_o_baja_exitosa_avisa_a_la_pantalla(self, cliente, tipo, operacion):
        """[CP-177]"""
        if operacion == "alta":
            respuesta = cliente.post(url_alta(tipo), {"nombre": "Nueva"})
        else:
            respuesta = cliente.post(url_confirmar_baja(tipo, crear(tipo, "Sin uso").pk))

        # Aviso de HTMX: la pantalla del inventario lo escucha para actualizar sus filtros.
        assert respuesta.headers.get("HX-Trigger") == "clasificacionesActualizadas"

    @pytest.mark.parametrize("tipo", TIPOS)
    @pytest.mark.parametrize("caso", ["alta_invalida", "baja_inexistente"])
    def test_si_la_operacion_no_se_realiza_no_avisa(self, cliente, tipo, caso):
        """[CP-178]"""
        if caso == "alta_invalida":
            respuesta = cliente.post(url_alta(tipo), {"nombre": ""})
        else:
            respuesta = cliente.post(url_confirmar_baja(tipo, 999999))

        assert "HX-Trigger" not in respuesta.headers
