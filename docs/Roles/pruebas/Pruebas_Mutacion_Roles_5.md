# Pruebas — Mutación 5 — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: la modificación de un rol (paso 4) |
| **Pruebas** | `apps/roles/tests/test_modificar_rol.py`, `test_models.py`, `test_admin.py` y `test_alta_rol.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Roles_4.md](Pruebas_FVerde_Roles_4.md) |
| **Método** | 23 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**20 de 23 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| El modelo: los permisos en la modificación | D01 a D04 | 4 |
| El admin: conserva los permisos del rol | AD1 | 1 |
| Las vistas: el acceso, los roles que no se modifican, la ventana, la confirmación, la modificación y los mensajes | V01 a V15 | 13 |
| Las plantillas | T01 a T03 | 2 |

## 2. Los que sobrevivieron

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| T03 | La ventana envía siempre a la confirmación del alta, también al modificar | CP-1207 revisaba lo que muestra la ventana, pero no a dónde envía el formulario; las demás pruebas envían directamente a las direcciones. | Hueco: se agregó a CP-1207 que el formulario de la ventana envía a la confirmación de la modificación de ese rol (mutación 6). |
| V14 | Los permisos marcados se toman sin pasar cada valor a su id | Django ya entrega los permisos del formulario como id, también al abrir la modificación: la conversión no hacía falta. | **Código de más**: se quitó y la línea quedó como en el alta (aprobado por el autor). El mutante ya no tiene qué quitar. |
| V15 | Si `Rol.modificar` informa un error, se vuelve a la ventana sin repetir los controles del principio | Solo cambia algo si otro pedido modifica o da de baja el rol en el mismo instante, y ese momento no se prueba. | **No cubierto por decisión del autor**: no se hace por ahora la prueba de dos conexiones al mismo tiempo. No es equivalente: en ese instante cambiaría lo que se muestra. |

Los detalles de cada mutante están en el registro de la corrida (runner `scratchpad/clientes/mutacion_roles4.py`).
