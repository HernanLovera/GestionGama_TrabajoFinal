# Pruebas — Mutación 3 — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: el alta de un rol (paso 3) |
| **Pruebas** | `apps/roles/tests/test_alta_rol.py` y `apps/roles/tests/test_vistas_roles.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Roles_3.md](Pruebas_FVerde_Roles_3.md) |
| **Método** | 25 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**21 de 25 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| El acceso, en cada paso | A01 a A04 | 4 |
| La ventana, los permisos, la confirmación, el registro y los mensajes | M01 a M14 | 11 |
| Las plantillas | T01 a T07 | 6 |

## 2. Los que sobrevivieron

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| T02 | El botón "Agregar rol" de la pantalla no abre la ventana | CP-1193 pedía la ventana por su dirección, sin pasar por el botón. | Hueco: se agregó a CP-1193 que el botón pide la ventana (mutación 4). |
| M08 | El Cancelar de la confirmación cierra todo, en lugar de volver a la ventana | CP-1199 pedía la dirección de volver directamente. | Hueco: se agregó a CP-1199 que el Cancelar lleva a volver (mutación 4). |
| M12 | Si `Rol.crear` informa un error, el formulario se muestra sin validarlo antes | La plantilla, al pedir los errores del formulario, lo valida igual: lo que se ve es lo mismo. | **Equivalente** (aprobado por el autor). |
| M14 | Aceptar en la confirmación registra sin pasar por el formulario | `Rol.crear` hace los mismos controles, con los mismos mensajes, y si informa un error se vuelve a la ventana con él: lo que ve el gerente es lo mismo. | **Equivalente** (aprobado por el autor). |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_r3_*.txt`; runner `mutacion_roles3.py`).
