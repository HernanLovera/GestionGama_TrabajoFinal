# Pruebas — Fase verde 7 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 2f, los logs de informes y el cierre del paso 2 (D-1177 a D-1181) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2135 a CP-2137 (`apps/informes/tests/test_auditoria.py`) y CP-2138 (`apps/auditoria/tests/test_cobertura.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_informes.md](PRUEBAS_auditoria_informes.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_7.md](Pruebas_FRoja_Auditoria_7.md) |
| **Implementación** | [IMPL-202](../implementaciones/IMPL-202_logs_de_informes.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 989): `apps/informes/auditoria.py` (nuevo) y el log dentro de `InformeVenta.generar`. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2172 pasan, 1 falla, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4029 pasan, 1 falla (CP-2138, esperada) y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

**La falla esperada.** CP-2138 exige que cada operación de la lista tenga un caso que verifique su log (D-1180) y falla por las cinco que todavía no lo tienen: &quot;Inicio de sesión&quot;, &quot;Inicio de sesión bloqueado&quot;, &quot;Cierre de sesión&quot; y &quot;Sesión vencida&quot; (paso 3) y &quot;Reporte de auditoría generado&quot; (paso 6). Sus otros dos controles se cumplen: la tabla no nombra operaciones fuera de la lista y cada uno de sus casos existe. Deja de fallar al terminar los pasos 3 y 6.

## 2. Lo que pasó antes, en la copia

Sin problemas: con la implementación, en la copia pasaron las 125 pruebas de informes y de auditoría, salvo CP-2138, que falló por las mismas cinco operaciones.

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2135 a CP-2137 (3 pruebas) | pasan |
| CP-2138 | falla, esperada (D-1180) |
| El resto de las pruebas de informes | pasan, sin cambios |
