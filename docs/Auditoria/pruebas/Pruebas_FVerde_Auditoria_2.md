# Pruebas — Fase verde 2 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2a, cómo se registran las operaciones (D-1136 a D-1144) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2049 a CP-2057 (`apps/auditoria/tests/test_registro.py`) y CP-128 a CP-131 (`apps/comun/tests/test_operaciones.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_registro.md](PRUEBAS_auditoria_registro.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_2.md](Pruebas_FRoja_Auditoria_2.md) |
| **Implementación** | [IMPL-197](../implementaciones/IMPL-197_registro_de_las_operaciones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 909): `apps/auditoria/servicios.py` (nuevo) y el registro del log en `ejecutar_operacion` (`apps/comun/operaciones.py`). Con ella, la corrección de D-1144 (un rechazo no deshace lo que la operación dejó guardado) y el caso CP-2057, también aprobados (respuesta 909). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2117 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1821 pasan).

**3938 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 11 pruebas de `test_registro.py` (las de CP-2049 a CP-2057). Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

## 2. Lo que pasó antes, en la copia

Con la primera versión de la implementación, la suite completa en la copia dio 16 fallas (clientes, descuentos, inventario y ventas): la transacción nueva de `ejecutar_operacion` deshacía también lo que una operación dejaba guardado antes de rechazarse. En 15 de esas pruebas, lo deshecho era el cambio de &quot;otro usuario&quot; que la prueba simula en el mismo instante; en CP-752, el vencimiento de la orden de pago cuando el pago llega fuera de plazo, un defecto real de esa versión (la orden habría quedado pendiente, con el stock apartado). Se corrigió la implementación (un rechazo sale de la transacción sin deshacerla) y D-1144, y se agregó CP-2057; con eso, las 16 pasan sin cambios. Al buscar el motivo, una corrida de esas pruebas sobre una base de prueba reusada dio errores engañosos (&quot;No tiene acceso&quot;), porque las pruebas sin transacción de la corrida anterior la habían vaciado, permisos incluidos; se descartó y se repitió creando la base. Todo esto se informó al autor antes de aprobar (respuestas 909).

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2049 a CP-2057 (11 pruebas) | pasan |
| CP-128 a CP-131 (adaptadas) | pasan |
| CP-752 y las otras 15 que fallaban con la primera versión | pasan, sin cambios |
