# Pruebas — Mutación 8 — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: consultar los permisos y los usuarios de un rol (paso 6) |
| **Pruebas** | `apps/roles/tests/test_consultas_rol.py`, `test_vistas_roles.py`, `test_alta_rol.py` y `test_modificar_rol.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Roles_6.md](Pruebas_FVerde_Roles_6.md) |
| **Método** | 24 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**24 de 24 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| El acceso: el gerente, el rol dado de baja y el que no existe | A01 a A03 | 3 |
| Los permisos: solo los del rol, el orden de los módulos y de los permisos, el título del módulo y las casillas marcadas del alta | P01 a P05 | 5 |
| Los usuarios: el orden, los dados de baja, los pendientes y el DNI | U01 a U04 | 4 |
| Las plantillas: los botones, el encabezado, el cierre, los títulos de módulo, los estados, el mensaje sin usuarios y el nombre | T01 a T12 | 12 |

P03 y P05 los detectan las pruebas del alta (CP-1193 y CP-1198): el agrupamiento separado lo usan también la ventana del alta y la de la modificación.
