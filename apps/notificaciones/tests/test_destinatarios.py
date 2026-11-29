"""
Pruebas de los destinatarios de las notificaciones (paso 3 de notificaciones) — Gestión Gama.

Pruebas de la función que decide a quién le llega la notificación de una
operación y por qué canal, según la tabla de destinatarios, quién la hizo (un
usuario o el sistema) y si salió bien; y la prueba de cobertura, que busca en el
código todas las operaciones que se anuncian y las compara con la tabla.

Fuentes: CU-116, CU-117, RNF-10 y las decisiones del autor D-1255 a D-1261
(docs/Notificaciones/pruebas/PRUEBAS_notificaciones_destinatarios.md), con
D-1241 y D-1174.

Los nombres nuevos: el módulo apps/notificaciones/destinatarios.py, con la
tabla REGLAS (cada operación con su regla: "quien", "quien_y_gerente",
"todos", "gerente" o "nadie") y la función destinatarios(operacion, usuario,
exito), que devuelve la lista de los destinatarios como pares (usuario, canal).
"""

import ast
from pathlib import Path

import pytest
from django.conf import settings

from apps.notificaciones.destinatarios import REGLAS, destinatarios
from apps.roles.models import Rol
from apps.usuarios.models import Usuario
from apps.usuarios.tests.ayudantes import crear_usuario

pytestmark = pytest.mark.django_db

PERSONAL = "Personal"
GESTION = "Gestión"


# ---------------------------------------------------------------------------- datos


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez (gerente@gama.com), activa."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def martin(db):
    """El empleado Martín Sosa (martin@gama.com), activo."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Martín",
        apellido_usuario="Sosa",
        correo_usuario="martin@gama.com",
    )


@pytest.fixture
def ana(db):
    """La empleada Ana Ruiz (ana@gama.com), activa."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Ana",
        apellido_usuario="Ruiz",
        correo_usuario="ana@gama.com",
    )


@pytest.fixture
def usuarios(gerente, martin, ana):
    """
    Los usuarios de la sección 1: la gerente, Martín y Ana, activos; Lucía
    López, dada de baja; y Pablo Díaz, con el registro pendiente.
    """
    crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Lucía",
        apellido_usuario="López",
        correo_usuario="lucia@gama.com",
        estado=Usuario.Estado.INACTIVO,
        baja=True,
    )
    crear_usuario(
        nombre_usuario="Pablo",
        apellido_usuario="Díaz",
        correo_usuario="pablo@gama.com",
        estado=Usuario.Estado.PENDIENTE,
    )
    return {"gerente": gerente, "martin": martin, "ana": ana}


def para(operacion, usuario=None, exito=True):
    """Los destinatarios, como (correo, canal); y que ninguno se repita."""
    lista = [(u.correo_usuario, canal) for u, canal in destinatarios(operacion, usuario, exito)]
    assert len(lista) == len(set(lista)), f"destinatarios repetidos: {lista}"
    return set(lista)


DEL_GERENTE = {("gerente@gama.com", PERSONAL), ("gerente@gama.com", GESTION)}
TODOS = {
    ("martin@gama.com", PERSONAL),
    ("ana@gama.com", PERSONAL),
    ("gerente@gama.com", PERSONAL),
    ("gerente@gama.com", GESTION),
}


# ############################################################################
# 1. LAS REGLAS — D-1256, D-1257
# ############################################################################


class TestLasReglas:
    def test_quien_la_hizo(self, usuarios):
        """[CP-2220]"""
        # Paso 1: Martín.
        assert para("Alta de producto", usuarios["martin"]) == {
            ("martin@gama.com", PERSONAL),
            ("gerente@gama.com", GESTION),
        }
        # Paso 2: la gerente, por los dos canales.
        assert para("Alta de producto", usuarios["gerente"]) == DEL_GERENTE
        # Paso 3: hecha por el sistema, al gerente.
        assert para("Actualización de catálogo", None) == DEL_GERENTE

    def test_quien_la_hizo_y_el_gerente(self, usuarios):
        """[CP-2221]"""
        # Paso 1: la consulta de Martín.
        assert para("Consulta de disponibilidad", usuarios["martin"]) == {
            ("martin@gama.com", PERSONAL),
            *DEL_GERENTE,
        }
        # Paso 2: la de la gerente, una vez por canal.
        assert para("Consulta de disponibilidad", usuarios["gerente"]) == DEL_GERENTE
        # Paso 3: la reposición no concretada de Ana.
        assert para("Reposición no concretada", usuarios["ana"]) == {
            ("ana@gama.com", PERSONAL),
            *DEL_GERENTE,
        }

    def test_todos(self, usuarios):
        """[CP-2222]"""
        # Paso 1: el pedido de Martín. Paso 2: el vencimiento de lotes.
        assert para("Pedido de mercancía", usuarios["martin"]) == TODOS
        assert para("Vencimiento de lotes", None) == TODOS

    def test_el_gerente(self, usuarios):
        """[CP-2223]"""
        assert para("Alta de usuario", usuarios["gerente"]) == DEL_GERENTE
        assert para("Informe mensual generado", None) == DEL_GERENTE

    def test_el_pago_sin_registrar(self, usuarios):
        """[CP-2319]"""
        # Ana es el cajero que creó la orden de Mercado Pago.
        assert para("Pago sin registrar", usuarios["ana"]) == {
            ("ana@gama.com", PERSONAL),
            *DEL_GERENTE,
        }


# ############################################################################
# 2. LAS FALLAS Y LAS OPERACIONES SIN NOTIFICACIÓN — D-1258, D-1259
# ############################################################################


class TestLasFallas:
    @pytest.mark.parametrize(
        ("operacion", "quien"),
        [
            ("Inicio de sesión", "martin"),
            ("Cierre de sesión", "martin"),
            ("Sesión vencida", None),
            ("Respuesta de consulta", None),
            ("Notificación de promoción", None),
        ],
    )
    def test_las_operaciones_que_no_se_notifican(self, usuarios, operacion, quien):
        """[CP-2224]"""
        assert para(operacion, usuarios.get(quien)) == set()

    @pytest.mark.parametrize(
        ("operacion", "quien"),
        [
            ("Pedido de mercancía", "martin"),
            ("Alta de producto", "martin"),
            ("Consulta de disponibilidad", "ana"),
            ("Modificación de fórmula de cálculo", "gerente"),
        ],
    )
    def test_las_fallas_de_un_usuario(self, usuarios, operacion, quien):
        """[CP-2225]"""
        usuario = usuarios[quien]
        esperado = (
            DEL_GERENTE
            if quien == "gerente"
            else {(usuario.correo_usuario, PERSONAL), ("gerente@gama.com", GESTION)}
        )
        assert para(operacion, usuario, exito=False) == esperado

    @pytest.mark.parametrize(
        ("operacion", "quien", "exito"),
        [
            ("Vencimiento de lotes", None, False),
            ("Respuesta de consulta", None, False),
            ("Sesión vencida", None, False),
            ("Cierre de sesión", "martin", False),
            ("Inicio de sesión bloqueado", None, True),
        ],
    )
    def test_las_fallas_del_sistema_y_de_las_sesiones(self, usuarios, operacion, quien, exito):
        """[CP-2226]"""
        assert para(operacion, usuarios.get(quien), exito=exito) == DEL_GERENTE


# ############################################################################
# LOS AVISOS DE LOS CASOS DE USO — D-1271, D-1272
# (docs/Notificaciones/pruebas/PRUEBAS_notificaciones_avisos_y_limpieza.md)
# ############################################################################


class TestLosAvisosDeLosCasosDeUso:
    def test_los_correos_de_la_consulta_que_no_se_enviaron(self, usuarios):
        """[CP-2239] pasos 2 y 3 (el paso 1, en las pruebas de la consulta manual)"""
        # Paso 2: el de una consulta de Ana.
        assert para("Correos de consulta no enviados", usuarios["ana"]) == {
            ("ana@gama.com", PERSONAL),
            *DEL_GERENTE,
        }
        # Paso 3: el de una consulta automática.
        assert para("Correos de consulta no enviados", None) == DEL_GERENTE

    def test_el_correo_de_una_cancelacion_automatica_que_no_se_envio(self, usuarios):
        """[CP-2240]"""
        assert para("Correo no enviado", None) == TODOS


# ############################################################################
# 3. LA TABLA COMPLETA — D-1255, D-1260
# ############################################################################

# La tabla de la sección 4 del documento, operación por operación.
QUIEN = "quien"
QUIEN_Y_GERENTE = "quien_y_gerente"
A_TODOS = "todos"
GERENTE = "gerente"
NADIE = "nadie"
CLASIFICACIONES = ("categoría", "marca", "modelo", "tamaño")

TABLA = {
    # Inventario
    **{f"Alta de {c}": QUIEN for c in CLASIFICACIONES},
    **{f"Baja de {c}": QUIEN for c in CLASIFICACIONES},
    "Alta de producto": QUIEN,
    "Modificación de producto": QUIEN,
    "Baja de producto": QUIEN,
    "Fraccionamiento de producto": QUIEN,
    "Modificación de umbral mínimo": QUIEN,
    "Carga de lotes": QUIEN,
    "Modificación de lotes": QUIEN,
    "Modificación de fórmula de cálculo": A_TODOS,
    "Modificación de precio en masa": A_TODOS,
    "Vencimiento de lotes": A_TODOS,
    # Descuentos
    "Alta de descuento por expiración": QUIEN,
    "Modificación de descuento por expiración": QUIEN,
    "Baja de descuento por expiración": QUIEN,
    "Alta de descuento por plazo": QUIEN,
    "Modificación de descuento por plazo": QUIEN,
    "Baja de descuento por plazo": QUIEN,
    "Activación de descuento por plazo": A_TODOS,
    "Desactivación de descuento por plazo": A_TODOS,
    "Inicio de descuento por expiración": A_TODOS,
    "Fin de descuento por expiración": A_TODOS,
    "Inicio de descuento por plazo": A_TODOS,
    "Fin de descuento por plazo": A_TODOS,
    # Ventas
    "Registro de venta": QUIEN,
    "Anulación de venta": QUIEN,
    "Confirmación de reserva": QUIEN,
    "Cancelación de reserva": QUIEN,
    "Cancelación automática de reserva": A_TODOS,
    "Pago sin registrar": QUIEN_Y_GERENTE,
    # Clientes
    "Alta de cliente": QUIEN,
    "Modificación de cliente": QUIEN,
    "Baja de cliente": QUIEN,
    "Reactivación de cliente": QUIEN,
    "Nueva reserva": A_TODOS,
    "Notificación de promoción": NADIE,
    "Clientes sin notificar": GERENTE,
    "Correo no enviado": A_TODOS,
    # Usuarios
    "Inicio de sesión": NADIE,
    "Cierre de sesión": NADIE,
    "Sesión vencida": NADIE,
    "Inicio de sesión bloqueado": GERENTE,
    "Solicitud de registro": GERENTE,
    "Vencimiento de registro": GERENTE,
    "Alta de usuario": GERENTE,
    "Rechazo de registro": GERENTE,
    "Modificación de roles": GERENTE,
    "Baja de usuario": GERENTE,
    "Reactivación de usuario": GERENTE,
    "Modificación de usuario": QUIEN,
    "Vinculación con Google": QUIEN,
    # Roles
    "Alta de rol": GERENTE,
    "Modificación de rol": GERENTE,
    "Baja de rol": GERENTE,
    # Proveedores
    "Alta de proveedor": QUIEN,
    "Modificación de proveedor": QUIEN,
    "Baja de proveedor": QUIEN,
    "Actualización de catálogo": QUIEN,
    "Modificación manual de catálogo": QUIEN,
    "Catálogo rechazado": GERENTE,
    "Catálogo con observaciones": GERENTE,
    "Consulta de disponibilidad": QUIEN_Y_GERENTE,
    "Consulta finalizada": QUIEN_Y_GERENTE,
    "Respuesta de consulta": NADIE,
    "Respuestas de consulta listas": GERENTE,
    "Cierre de consulta": GERENTE,
    "Reposición automática": GERENTE,
    "Correos de consulta no enviados": QUIEN_Y_GERENTE,
    "Aplicación de precio de compra": A_TODOS,
    # Pedidos
    "Pedido de mercancía": A_TODOS,
    "Pedido de reposición automática": A_TODOS,
    "Llegada de pedido": A_TODOS,
    "Rechazo de pedido": A_TODOS,
    "Reposición no concretada": QUIEN_Y_GERENTE,
    # Informes
    "Informe mensual generado": GERENTE,
    "Informe mensual no generado": GERENTE,
    "Informe mensual sin enviar": GERENTE,
    "Informe de ventas generado": GERENTE,
    "Informe de ventas no generado": GERENTE,
    "Informe de ventas sin enviar": GERENTE,
    # Auditoría
    "Reporte de auditoría generado": GERENTE,
    "Reporte de auditoría no generado": GERENTE,
    "Reporte de auditoría sin enviar": GERENTE,
}


# ---------------------------------------------------------------------------- la búsqueda


def textos(nodo):
    """
    Los nombres de operación que puede tomar una expresión: sus textos fijos (también
    los de un "if ... else ..."); el f-string de las clasificaciones, con cada una.
    """
    if isinstance(nodo, ast.JoinedStr):
        fijo = "".join(p.value for p in nodo.values if isinstance(p, ast.Constant))
        return {f"{fijo}{c}" for c in CLASIFICACIONES}
    if isinstance(nodo, ast.IfExp):
        # Los dos resultados posibles, no la condición.
        return textos(nodo.body) | textos(nodo.orelse)
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, str):
        return {nodo.value}
    return set()


def funcion_que_contiene(arbol, objetivo):
    for funcion in ast.walk(arbol):
        if isinstance(funcion, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(n is objetivo for n in ast.walk(funcion)):
                interior = funcion
    return interior


def operacion_de_la_llamada(llamada, posicion):
    """La expresión de la operación: el argumento en esa posición, o "operacion"."""
    for clave in llamada.keywords:
        if clave.arg == "operacion":
            return clave.value
    return llamada.args[posicion] if len(llamada.args) > posicion else None


def resolver(arbol, nodo, llamada):
    """
    Los nombres que toma la expresión de la operación de una llamada. Si es una
    variable, los valores que se le asignan en su función; si es un parámetro de
    la función (que reenvía el anuncio), los de cada llamada a esa función en el
    mismo archivo.
    """
    if not isinstance(nodo, ast.Name):
        return textos(nodo)
    funcion = funcion_que_contiene(arbol, llamada)
    asignados = set()
    for n in ast.walk(funcion):
        if isinstance(n, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == nodo.id for t in n.targets
        ):
            asignados |= textos(n.value) - {""}
    if asignados:
        return asignados
    parametros = [a.arg for a in funcion.args.args]
    if nodo.id not in parametros:
        return set()
    posicion = parametros.index(nodo.id)
    encontrados = set()
    for otra in ast.walk(arbol):
        if (
            isinstance(otra, ast.Call)
            and isinstance(otra.func, ast.Name)
            and otra.func.id == funcion.name
        ):
            expresion = operacion_de_la_llamada(otra, posicion)
            if expresion is not None:
                encontrados |= resolver(arbol, expresion, otra)
    return encontrados


def operaciones_anunciadas():
    """Todas las operaciones que el código del sistema anuncia."""
    encontradas = set()
    for archivo in sorted((Path(settings.BASE_DIR) / "apps").glob("**/*.py")):
        if "tests" in archivo.parts or "migrations" in archivo.parts:
            continue
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        for llamada in ast.walk(arbol):
            if not isinstance(llamada, ast.Call):
                continue
            nombre = ast.unparse(llamada.func)
            if nombre.endswith("ejecutar_operacion") and archivo.name != "operaciones.py":
                expresion = operacion_de_la_llamada(llamada, 1)
            elif nombre.endswith("operacion_realizada.send_robust") or nombre.endswith(
                "operacion_realizada.send"
            ):
                expresion = operacion_de_la_llamada(llamada, 99)
            else:
                continue
            encontradas |= resolver(arbol, expresion, llamada)
    return encontradas


class TestLaTabla:
    def test_ninguna_operacion_fuera_de_la_tabla(self):
        """[CP-2227]"""
        # Paso 1: las operaciones que el código anuncia.
        anunciadas = operaciones_anunciadas()

        # Paso 2: las mismas que la tabla, cada una con la regla del documento.
        assert anunciadas == set(TABLA), (
            f"sin regla: {sorted(anunciadas - set(TABLA))}; "
            f"en la tabla y no anunciadas: {sorted(set(TABLA) - anunciadas)}"
        )
        assert REGLAS == TABLA
