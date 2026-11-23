# Pruebas — Fase verde 4 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2c, los logs de ventas y de clientes (D-1152 a D-1158) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2080 a CP-2089 (`apps/ventas/tests/test_auditoria.py`), CP-2090 a CP-2095 (`apps/clientes/tests/test_auditoria.py`) y CP-2053 adaptada (`apps/auditoria/tests/test_registro.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_ventas_clientes.md](PRUEBAS_auditoria_ventas_clientes.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_4.md](Pruebas_FRoja_Auditoria_4.md) |
| **Implementación** | [IMPL-199](../implementaciones/IMPL-199_logs_de_ventas_y_clientes.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 946): la lista de 71 operaciones (`apps/auditoria/servicios.py`); `apps/ventas/auditoria.py` y `apps/clientes/auditoria.py` (nuevos); las instancias en las vistas de ventas (la venta en efectivo y con Mercado Pago, la anulación, la cancelación y las dos confirmaciones de reserva) y de clientes; las cancelaciones automáticas (`apps/ventas/servicios.py`) y la nueva reserva (`apps/clientes/models.py`). Con ella, la corrección del resultado esperado de CP-2080 (en la prueba y en el documento) y de CP-2093 (en el documento): la instancia anterior de un alta tiene sus afectados, también aprobada (respuesta 946). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2153 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1831 pasan).

**3984 pasan, 0 fallan y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

## 2. Lo que pasó antes, en la copia

- **Lo esperado de CP-2080 y CP-2093.** La prueba de CP-2080 esperaba el registro de una venta sin instancia anterior, y el documento decía lo mismo de CP-2080 y de CP-2093; pero los afectados figuran en las dos instancias (D-1137, D-1153): la anterior de una venta tiene solo sus productos, y la de una nueva reserva, solo el enlace. El sistema lo hacía bien; se corrigió lo esperado y se informó al autor antes de aprobar (respuesta 946).
- **Un script cortado.** El script que aplicó la implementación en la copia se detuvo en las vistas de clientes, porque un texto que buscaba no coincidía, con lo anterior ya aplicado; se corrigió y se aplicó solo lo que faltaba. Se informó al autor (respuesta 946).
- Con la implementación terminada, en la copia pasaron las 1061 pruebas de ventas, clientes y auditoría y las 1453 de inventario y descuentos (1 omitida, CP-281), que también disparan cancelaciones automáticas.
- La segunda parte de la suite corrió a la par de la mutación, en otra base de prueba, y tardó más (20 minutos).

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2080 a CP-2089 (10 pruebas) | pasan |
| CP-2090 a CP-2095 (6 pruebas) | pasan |
| CP-2053 (adaptada) y el resto de `test_registro.py` | pasan |
