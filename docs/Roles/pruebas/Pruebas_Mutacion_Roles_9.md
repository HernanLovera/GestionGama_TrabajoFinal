# Pruebas — Mutación 9 — Roles

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de roles: la casilla de cada módulo (D-709) |
| **Pruebas** | `apps/roles/tests/test_alta_rol.py` y `apps/roles/tests/test_modificar_rol.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Roles_7.md](Pruebas_FVerde_Roles_7.md) |
| **Método** | 14 mutantes de la plantilla de la ventana, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura. El código de las funciones no se muta: lo que hacen al hacer clic no se ejecuta en las pruebas (D-709) y lo verifica el autor en el navegador. |

---

## 1. Resultado

**14 de 14 detectados.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| T01 | La fila del módulo sin la casilla | CP-1313 |
| T02 | La casilla con `name` (se enviaría) | CP-1313 |
| T03 | La casilla llega marcada | CP-1313 |
| T04 | El id sin el módulo en minúscula | CP-1313 |
| T05 | La casilla sin `data-modulo` | CP-1313 |
| T06 | La casilla sin `marcarModulo` | CP-1313 |
| T07 | El nombre del módulo sin etiqueta | CP-1313 |
| T08 | La casilla antes del nombre | CP-1313 |
| T09 | El permiso sin `data-modulo` | CP-1313 |
| T10 | El permiso sin `actualizarModulo` | CP-1313 |
| T11 | El permiso avisa a otro módulo | CP-1313 |
| T12 | Sin la función `marcarModulo` | CP-1313 |
| T13 | Sin la función `actualizarModulo` | CP-1313 |
| T14 | La casilla sin la clase `casilla-modulo` | CP-1313 |
