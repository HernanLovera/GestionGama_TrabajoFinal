# Pruebas — Fase roja 18 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos: corrección del paso 11c-2, la propuesta de lotes con dos decimales como mucho (D-260) |
| **Pruebas** | CP-493, en `apps/descuentos/tests/test_servicios.py`, y CP-494, en `apps/inventario/tests/test_vistas_fraccionar.py` |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (CP-493, D-260) y [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md) (sección 17, CP-494) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_16.md](Pruebas_FVerde_Descuentos_16.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. La ejecución se hizo en una copia. |

---

## 1. Método

La copia tiene el código del proyecto sin cambios: la propuesta multiplica los paquetes descontados por el contenido del paquete sin dejar el resultado en dos decimales. No hizo falta ninguna pieza vacía. Corren las pruebas de los dos archivos tocados.

## 2. Resultado

| Dato (casos del paso) | Cantidad |
|---|---|
| Casos ejecutados | 3 |
| Pasaron | 0 |
| Fallaron | 3 |
| Omitidos | 0 |

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-493 | `test_la_propuesta_tiene_dos_decimales_como_mucho` | FALLÓ | `AssertionError: assert --4 <= 2` |
| CP-494 | `test_un_lote_del_paquete_que_se_descuenta_entero[carga_todo]` | FALLÓ | `assert None == 'true'` |
| CP-494 | `test_un_lote_del_paquete_que_se_descuenta_entero[faltan_unidades]` | FALLÓ | `assert None == 'true'` |

Las fallas reproducen el error que encontró el autor. En CP-493, la propuesta tiene una cantidad con cuatro decimales (100.0000): el lote de 4 bolsas se descontó entero y su cantidad (4.00) se multiplicó por el contenido (25.00), los dos leídos de la base. En CP-494, en los dos casos, "Aceptar" no guarda: la cantidad de 500.0000 no pasa la validación del lote y la carga queda abierta con el error.

**Próximo paso:** la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Descuentos_17.md`).
