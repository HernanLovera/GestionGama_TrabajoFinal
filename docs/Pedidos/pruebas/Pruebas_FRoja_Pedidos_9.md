# Pruebas — Fase roja 9 (TDD) — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Gestión de pedidos: paso 10b, el pedido automático (CU-102; D-1040 a D-1042) |
| **Pruebas** | CP-1948 a CP-1950 (`apps/pedidos/tests/test_models.py`, sección 9); CP-1951 a CP-1953 (`apps/proveedores/tests/test_models.py`, sección 26); CP-1954 (`apps/pedidos/tests/test_vistas_pedido_automatico.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Pedidos_8.md](Pruebas_FRoja_Pedidos_8.md) |
| **Cambios en el proyecto** | Solo las pruebas y los documentos de pruebas, aprobados por el autor (respuestas 668 a 678, 20/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/pedidos/tests/test_models.py apps/pedidos/tests/test_vistas_pedido_automatico.py apps/proveedores/tests/test_models.py`.

## 2. Resumen

**6 fallan y 175 pasan.** Las que fallan, por lo que falta implementar. CP-1953 (una consulta manual no pide sola) pasa: describe lo que el cierre ya hace hoy, y queda para verificar que el cambio no lo altere.

## 3. Detalle

| Pruebas | Cuántas | Por qué |
|---|---|---|
| CP-1948 | 1 | Un pedido sin usuario se rechaza: &quot;Falta el usuario que hizo el pedido.&quot; (todavía no queda automático). |
| CP-1949, CP-1950 | 2 | No existe `apps/pedidos/tasks.py` con la tarea `realizar_pedido_automatico`. |
| CP-1951, CP-1954 | 2 | El cierre de una consulta automática con ofertas la deja Respondida, sin pedido. |
| CP-1952 | 1 | El cierre sin ofertas no anuncia que la reposición no se concretó. |
