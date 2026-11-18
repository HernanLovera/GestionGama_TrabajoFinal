# Pruebas — Mutación 6 — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: la modificación de un rol (paso 4) |
| **Pruebas** | `apps/roles/tests/test_modificar_rol.py`, `test_models.py`, `test_admin.py` y `test_alta_rol.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Roles_5.md](Pruebas_Mutacion_Roles_5.md) |
| **Método** | Los sobrevivientes de la mutación 5, con el paso agregado a CP-1207 y la línea de los permisos marcados simplificada (aprobados por el autor). |

---

## 1. Resultado

**T03 detectado: en total, 21 de 22 aplicables; V15 no cubierto por decisión del autor.**

| Mutante | Resultado |
|---|---|
| T03 | Detectado por CP-1207 (el formulario de la ventana envía a la confirmación de la modificación). |
| V14 | Ya no aplica: el código que quitaba se eliminó. |
| V15 | Sobrevive, como se esperaba: el momento en que otro pedido cambia el rol no se prueba por ahora. |

Con los cambios, las pruebas de roles pasan (101), y los hooks de pre-commit también.
