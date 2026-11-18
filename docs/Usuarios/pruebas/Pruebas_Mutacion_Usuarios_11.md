# Pruebas — Mutación 11 — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: modificar los roles de un usuario (paso 7) |
| **Pruebas** | `apps/usuarios/tests/test_modificar_roles.py` y `apps/usuarios/tests/test_usuarios.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Usuarios_10.md](Pruebas_Mutacion_Usuarios_10.md) |
| **Método** | Los sobrevivientes de la mutación 10, con el paso agregado a CP-1244 (aprobado por el autor). |

---

## 1. Resultado

**V09 detectado: en total, 35 de 36; B06 no cubierto por decisión del autor.**

| Mutante | Resultado |
|---|---|
| V09 | Detectado por CP-1244 (la búsqueda devuelve solo la tabla y la caja). |
| B06 | Sobrevive, como se esperaba: el instante en que otro pedido cambia algo no se prueba por ahora. |
