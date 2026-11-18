# Pruebas — Mutación 2 — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | El paso 2: la pantalla de proveedores, el botón del menú y el permiso de ver los proveedores (D-798 a D-808) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_proveedores.py` (CP-1439 a CP-1455) y `apps/roles/tests/test_models.py` (la migración del permiso, CP-1456, y los casos de los permisos del sistema) |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_3.md](Pruebas_FVerde_Proveedores_3.md) |
| **Método** | 36 mutantes de la vista, el formulario, las tres plantillas, el menú lateral y la migración del permiso, en una copia del proyecto. Cada uno se aplica, se corren las pruebas y se restaura. Se cuentan solo las pruebas que fallan por el mutante: CP-1443 y CP-1444 (las pestañas de los pasos 7 y 12) fallan sin mutantes y no se cuentan. |

---

## 1. Resultado

**36 de 36 detectados.** Los 15 casos del paso que pasan tienen al menos un mutante propio que los hace fallar, y también CP-1456. CP-1443 y CP-1444 no se pueden verificar todavía: fallan hasta que existan las pantallas de sus pestañas (D-799).

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| V01 | La pantalla no pide la sesión | `proveedores.py` | CP-1439 |
| V02 | La pantalla no controla el permiso | `proveedores.py` | CP-1440 |
| V03 | Controla otro permiso | `proveedores.py` | CP-1440 |
| V04 | Solo los activos | `proveedores.py` | CP-1445, CP-1447, CP-1448, CP-1452, CP-1455 |
| V05 | Orden inverso | `proveedores.py` | CP-1447, CP-1452, CP-1455 |
| V06 | La búsqueda distingue mayúsculas | `proveedores.py` | CP-1450, CP-1452, CP-1453, CP-1455 |
| V07 | La búsqueda es por el comienzo del nombre | `proveedores.py` | CP-1452 |
| V08 | La búsqueda no quita los espacios | `forms.py` | CP-1452, CP-1455 |
| V09 | 16 por página | `proveedores.py` | CP-1449, CP-1455 |
| V10 | El total es el de la página | `proveedores.py` | CP-1449 |
| V11 | Los enlaces llevan lo enviado sin validar | `proveedores.py` | CP-1455 |
| V12 | Al buscar devuelve la pantalla completa | `proveedores.py` | CP-1453 |
| V13 | El contador siempre en plural | `proveedores.html` | CP-1450 |
| V14 | El contador al buscar siempre en plural | `_respuesta_filtrado.html` | CP-1450, CP-1453 |
| V15 | El contador al buscar no se reemplaza | `_respuesta_filtrado.html` | CP-1453 |
| V16 | Sin el guion de un dato vacío | `_tabla_proveedores.html` | CP-1448 |
| V17 | Siempre Activo | `_tabla_proveedores.html` | CP-1448 |
| V18 | El teléfono no se muestra en el detalle | `_tabla_proveedores.html` | CP-1448 |
| V19 | Estado después de Acciones | `_tabla_proveedores.html` | CP-1445 |
| V20 | Sin el botón Agregar proveedor | `proveedores.html` | CP-1445 |
| V21 | Sin el botón Consulta de disponibilidad | `proveedores.html` | CP-1445 |
| V22 | Sin el botón Ver catálogo | `_tabla_proveedores.html` | CP-1446 |
| V23 | Sin el botón Ver pedidos pendientes | `_tabla_proveedores.html` | CP-1446 |
| V24 | Otro rótulo para modificar | `_tabla_proveedores.html` | CP-1446 |
| V25 | Otro rótulo para dar de baja | `_tabla_proveedores.html` | CP-1446 |
| V26 | La pestaña Proveedores no está activa | `proveedores.html` | CP-1442 |
| V27 | Sin mensaje cuando no hay resultados | `_tabla_proveedores.html` | CP-1451 |
| V28 | La búsqueda no usa el formulario | `proveedores.py` | CP-1455 |
| V29 | Ver la lista se anuncia | `proveedores.py` | CP-1454 |
| V30 | El botón del menú no depende del permiso | `sidebar.html` | CP-1441 |
| V31 | El botón del menú no se marca activo | `sidebar.html` | CP-1441 |
| V32 | El botón del menú lleva a otro lado | `sidebar.html` | CP-1441 |
| V33 | El Empleado no recibe el permiso | `0005_permiso_de_ver_proveedores.py` | CP-1033, CP-1067, CP-1123, CP-1124, CP-1441, CP-1442, CP-1445, CP-1446, CP-1447, CP-1448, CP-1449, CP-1450, CP-1451, CP-1452, CP-1453, CP-1455, CP-1456 |
| V34 | Todos los roles reciben el permiso | `0005_permiso_de_ver_proveedores.py` | CP-1456 |
| V35 | Otra descripción del permiso | `0005_permiso_de_ver_proveedores.py` | CP-1032, CP-1456 |
| V36 | El botón del menú en Administración | `sidebar.html` | CP-1441 |

## 2. Observaciones

- **V33 (el Empleado no recibe el permiso)** hace fallar casi toda la pantalla, porque las pruebas entran con un empleado; lo detectan también las pruebas de roles que fijan los permisos del Empleado (CP-1033, CP-1067, CP-1123, CP-1124) y la de la migración (CP-1456).
- **V36 (el botón en Administración)** cambia dos cosas a la vez: saca el botón de Operación y lo pone en Administración, como lo vería el gerente.
- No hubo huecos: no hace falta cambiar ninguna prueba.
