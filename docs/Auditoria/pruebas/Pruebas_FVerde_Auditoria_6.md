# Pruebas — Fase verde 6 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2e, los logs de proveedores y de pedidos (D-1167 a D-1176) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2115 a CP-2126 (`apps/proveedores/tests/test_auditoria.py`), CP-2127 a CP-2132 (`apps/pedidos/tests/test_auditoria.py`) y CP-2133 (en las pruebas de auditoría de descuentos, ventas y usuarios) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_proveedores_pedidos.md](PRUEBAS_auditoria_proveedores_pedidos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_6.md](Pruebas_FRoja_Auditoria_6.md) |
| **Implementación** | [IMPL-201](../implementaciones/IMPL-201_logs_de_proveedores_y_pedidos.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 980): la lista de 72 operaciones (`apps/auditoria/servicios.py`); `apps/proveedores/auditoria.py` y `apps/pedidos/auditoria.py` (nuevos); los logs del catálogo, las consultas, la respuesta, el cierre y la finalización en `apps/proveedores/models.py`, con el cierre que falla (D-1176); los de los pedidos en `apps/pedidos/models.py`; las instancias en las vistas de proveedores, del gráfico, de la llegada y del rechazo; el anuncio de las fallas de las operaciones automáticas (D-1174), también en descuentos, ventas y usuarios. Con ella, las correcciones de CP-2124 y de CP-1529 (`test_buzon.py`). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2172 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1853 pasan).

**4025 pasan, 0 fallan y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

CP-2134 se agregó después, por la mutación (respuesta 981); con él, en el proyecto pasan las 20 pruebas de auditoría de proveedores y de pedidos.

## 2. Lo que pasó antes, en la copia

- **CP-2124.** La consulta deja su log desde el modelo, así que también lo deja la que la prueba arma como dato: la prueba esperaba ningún log, y lo que verifica es que no haya log de la respuesta. Se corrigió lo esperado.
- **CP-1529** (`apps/proveedores/tests/test_buzon.py`), una prueba anterior: con D-1174, el catálogo por correo que falla envía también el anuncio de la actualización fallida; la prueba esperaba solo los avisos de rechazo. Se corrigió lo esperado.
- **El cierre que falla.** Al implementar se vio que una falla del cierre de la consulta llegaba hasta la página del proveedor, aunque su respuesta ya estaba guardada; se agregó `Consulta.cerrar_o_avisar` (D-1176).
- Las tres cosas se informaron al autor antes de aprobar (respuesta 980). Con ellas, en la copia pasaron las 1280 pruebas de proveedores, pedidos, auditoría y usuarios y las 2261 de ventas, descuentos e inventario (1 omitida, CP-281).

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2115 a CP-2126 (13 pruebas) | pasan |
| CP-2127 a CP-2132 (6 pruebas) | pasan |
| CP-2133 (3 pasos) | pasan |
| CP-1529 (corregida) y el resto de `test_buzon.py` | pasan |
