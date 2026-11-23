# Pruebas — Fase verde 3 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 2b, los logs de inventario y de descuentos (D-1145 a D-1151) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2058 a CP-2069 (`apps/inventario/tests/test_auditoria.py`), CP-2070 a CP-2078 (`apps/descuentos/tests/test_auditoria.py`) y CP-463, CP-465 y CP-466 adaptadas (`apps/inventario/tests/test_vistas_lotes.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_inventario_descuentos.md](PRUEBAS_auditoria_inventario_descuentos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_3.md](Pruebas_FRoja_Auditoria_3.md) |
| **Implementación** | [IMPL-198](../implementaciones/IMPL-198_logs_de_inventario_y_descuentos.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 922): `agregar_afectado` y la lista de 73 operaciones (`apps/auditoria/servicios.py`); `apps/inventario/auditoria.py` y `apps/descuentos/auditoria.py` (nuevos); las instancias en las vistas de clasificaciones, productos, umbral, lotes y fórmula, y en las de descuentos por plazo y por expiración; el vencimiento de lotes (`apps/inventario/tasks.py`) y el inicio y el fin de los descuentos por expiración (`apps/descuentos/tasks.py`); la distinción entre &quot;Carga de lotes&quot; y &quot;Modificación de lotes&quot;. Con ella, la corrección del resultado esperado de CP-2068 en la prueba y en el documento (el IVA y la ganancia de la fórmula son números enteros), también aprobada (respuesta 922). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2146 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1821 pasan).

**3967 pasan, 0 fallan y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

## 2. Lo que pasó antes, en la copia

Al implementar, la prueba de CP-2068 falló porque esperaba el IVA y la ganancia de la fórmula como texto con decimales (&quot;21.00&quot;), y en el modelo son números enteros: el log los guarda como 21, 103 y 110. El sistema hacía lo correcto; se corrigió el resultado esperado en la prueba y en el caso del documento, y se informó al autor antes de aprobar (respuesta 922). En la copia, con la implementación terminada, pasaron las 1507 pruebas de inventario, descuentos, auditoría y común (1 omitida, CP-281).

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2058 a CP-2068 (17 pruebas) | pasan |
| CP-2069 | pasa |
| CP-2070 a CP-2078 (9 pruebas) | pasan |
| CP-463, CP-465 y CP-466 (adaptadas) | pasan |
