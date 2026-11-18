# Pruebas — Mutación 3 — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | El paso 3: el alta, la modificación y la baja de proveedores, sus permisos y la migración (D-809 a D-824) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_abm.py` (CP-1457 a CP-1483), `apps/roles/tests/test_models.py` (CP-1484 y los permisos del sistema) y `apps/usuarios/tests/test_servicios.py` (CP-1126) |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_4.md](Pruebas_FVerde_Proveedores_4.md) |
| **Método** | 39 mutantes de las vistas, los formularios, las plantillas y la migración, en una copia del proyecto. Cada uno se aplica, se corren las pruebas y se restaura. Los mutantes A01 a A37 se pensaron desde las reglas del paso; A38 y A39 se agregaron después, para los dos casos que no tenían un mutante propio (CP-1466 y CP-1475). |

---

## 1. Resultado

**38 de 39 detectados.** Los 28 casos del paso (CP-1457 a CP-1484) tienen al menos un mutante propio que los hace fallar.

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| A01 | El formulario del alta no controla el permiso | `proveedores.py` | CP-1459 |
| A02 | La confirmación del alta no controla el permiso | `proveedores.py` | CP-1459 |
| A03 | Volver del alta no controla el permiso | `proveedores.py` | CP-1459 |
| A04 | Aceptar el alta no controla el permiso | `proveedores.py` | CP-1459 |
| A05 | Modificar y dar de baja no controlan el permiso | `proveedores.py` | CP-1459 |
| A06 | Un proveedor inexistente no se informa | `proveedores.py` | CP-1470 |
| A07 | No se controla si el proveedor está dado de baja | `proveedores.py` | CP-1470 |
| A08 | La baja no controla los pendientes antes de confirmar | `proveedores.py` | CP-1478 |
| A09 | La baja no controla la contraseña | `proveedores.py` | CP-1479 |
| A10 | Cualquier contraseña es correcta | `forms.py` | CP-1479 |
| A11 | Otro mensaje sin contraseña | `forms.py` | CP-1479 |
| A12 | La confirmación del alta sin el correo | `proveedores.py` | CP-1461, CP-1463 |
| A13 | La confirmación de la modificación con el nombre nuevo | `proveedores.py` | CP-1471 |
| A14 | La baja sin el aviso de lo que deja de hacer | `proveedores.py` | CP-1477 |
| A15 | El alta no se anuncia | `proveedores.py` | CP-1465, CP-1468 |
| A16 | Otro mensaje de éxito del alta | `proveedores.py` | CP-1465 |
| A17 | Otro mensaje de falla del alta | `proveedores.py` | CP-1468 |
| A18 | El éxito de la modificación con el nombre anterior | `proveedores.py` | CP-1473, CP-1476 |
| A19 | Otro mensaje de falla de la modificación | `proveedores.py` | CP-1476 |
| A20 | Otro mensaje de éxito de la baja | `proveedores.py` | CP-1480 |
| A21 | Otro mensaje de falla de la baja | `proveedores.py` | CP-1482 |
| A22 | Un pendiente al aceptar la baja recarga | `proveedores.py` | CP-1481 |
| A23 | Un error al aceptar el alta recarga | `proveedores.py` | **Sobrevivió**; sin prueba, por decisión del autor (D-824) |
| A24 | La modificación incluye el correo | `forms.py` | CP-1469, CP-1471, CP-1472, CP-1473, CP-1474, CP-1476, CP-1483 |
| A25 | Sin la aclaración de opcional | `forms.py` | CP-1460, CP-1469 |
| A26 | Volver del alta no muestra los datos validados | `proveedores.py` | CP-1464 |
| A27 | La confirmación reenvía lo recibido sin validar | `proveedores.py` | CP-1462 |
| A28 | El teléfono obligatorio en la ventana | `forms.py` | CP-1463 |
| A29 | Un proveedor inactivo tiene los botones | `_tabla_proveedores.html` | CP-1458, CP-1480 |
| A30 | Modificar sin el permiso | `_tabla_proveedores.html` | CP-1458 |
| A31 | Dar de baja sin el permiso | `_tabla_proveedores.html` | CP-1458 |
| A32 | Agregar sin el permiso | `proveedores.html` | CP-1458 |
| A33 | El Empleado también recibe los permisos | `0006_permisos_de_proveedores.py` | CP-1033, CP-1067, CP-1123, CP-1124, CP-1126, CP-1458, CP-1459, CP-1484 |
| A34 | Otra descripción de un permiso | `0006_permisos_de_proveedores.py` | CP-1032, CP-1484 |
| A35 | Aceptar la baja no pide la sesión | `proveedores.py` | CP-1457 |
| A36 | El botón de modificar no abre su ventana | `_tabla_proveedores.html` | CP-1458 |
| A37 | El alta no deja el correo único al aceptar | `proveedores.py` | CP-1467, CP-1483 |
| A38 | Los obligatorios con el mensaje de Django | `forms.py` | CP-1466, CP-1474 |
| A39 | Aceptar la modificación de un proveedor dado de baja mientras tanto recarga | `proveedores.py` | CP-1470, CP-1475 |

## 2. El mutante que sobrevive

- **A23 (un rechazo del modelo al aceptar el alta recarga la pantalla).** Desde la pantalla, el formulario ya controla el correo repetido antes de guardar (CP-1466, CP-1467): el rechazo del modelo solo llega con dos altas simultáneas del mismo correo, que pasan las dos el formulario y la base rechaza la segunda. Esa carrera está probada en el modelo (CP-1398: la segunda alta recibe el error del correo repetido); lo que hace la ventana con ese error queda sin prueba de pantalla, por decisión del autor (D-824), como el mismo camino del alta de clientes. Simular que `crear` rechaza el alta sería simular una pieza propia del módulo (contra D-43); una prueba con dos altas simultáneas reales en la pantalla sería la alternativa.

## 3. Observaciones

- **A33 (el Empleado también recibe los permisos)** lo detectan las pruebas de roles y usuarios que fijan los permisos del Empleado, la de la migración y las de los botones y el acceso de la pantalla.
- **A39** cambia dos cosas a la vez: el control del estado al abrir cada paso y lo que hace Aceptar con el rechazo del modelo; así se ve que CP-1475 exige que la ventana informe la baja hecha mientras tanto.
- No hubo que cambiar ninguna prueba.
