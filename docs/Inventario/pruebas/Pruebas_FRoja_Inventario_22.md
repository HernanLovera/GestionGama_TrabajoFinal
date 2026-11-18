# Pruebas — Fase roja 22 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 1, clasificaciones. El mensaje de éxito nombra la clasificación entre comillas |
| **Pruebas** | `apps/inventario/tests/test_vistas_clasificaciones.py`: CP-139 y CP-147 (ajustados), 8 casos |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_22.md](Pruebas_FVerde_Inventario_22.md) |
| **Cambios en el proyecto** | Con la aprobación del autor, CP-139 (alta) y CP-147 (baja) verifican además que el mensaje de éxito nombre la clasificación entre comillas, en las cuatro clasificaciones. |

Este documento incluye **solo las pruebas ajustadas**.

---

## 1. Por qué se ajustaron

El autor pidió que, en el mensaje de éxito del alta y de la baja, el nombre de la clasificación vaya entre comillas, en las cuatro clasificaciones: por ejemplo, Tamaño "Tamaño 1" registrado con éxito. Las pruebas verifican que el HTML contenga el nombre entre comillas (`&quot;`, como Django escribe las comillas en la página).

## 2. Ejecución

En el proyecto, contra la implementación actual, que nombra la clasificación sin comillas: `pytest apps/inventario/tests/test_vistas_clasificaciones.py -k "test_alta_valida or test_confirmar_baja and not producto" --create-db`.

| Dato | Valor |
|---|---|
| Casos ejecutados | **8** (2 CP × 4 clasificaciones) |
| Fallaron | **8**: todos en la verificación de las comillas, la regla nueva |
| Pasaron | **0** |

## 3. Resultado por caso

| CP | Título | Caso | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-139 | Alta válida | `test_alta_valida[categoria]` | FALLÓ | `assert '&quot;nueva&quot;' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>categoría nueva registrada con éxito.</p>\n...01…` |
| CP-139 | Alta válida | `test_alta_valida[marca]` | FALLÓ | `assert '&quot;nueva&quot;' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>marca nueva registrada con éxito.</p>\n</di...01…` |
| CP-139 | Alta válida | `test_alta_valida[modelo]` | FALLÓ | `assert '&quot;nueva&quot;' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>modelo nueva registrado con éxito.</p>\n</d...01…` |
| CP-139 | Alta válida | `test_alta_valida[tamano]` | FALLÓ | `assert '&quot;nueva&quot;' in '\n\n\n<div class="modal-exito clasificacion-exito" role="status">\n <p>tamaño nueva registrado con éxito.</p>\n</d...01…` |
| CP-147 | Confirmar la baja | `test_confirmar_baja[categoria]` | FALLÓ | `assert '&quot;sin uso&quot;' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` |
| CP-147 | Confirmar la baja | `test_confirmar_baja[marca]` | FALLÓ | `assert '&quot;sin uso&quot;' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` |
| CP-147 | Confirmar la baja | `test_confirmar_baja[modelo]` | FALLÓ | `assert '&quot;sin uso&quot;' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` |
| CP-147 | Confirmar la baja | `test_confirmar_baja[tamano]` | FALLÓ | `assert '&quot;sin uso&quot;' in '\n\n<div class="modal-fondo" id="modal-clasificaciones">\n <div class="modal-caja modal-caja-lista" role="dialog" ...…` |

Todos fallan en la línea nueva (`"&quot;nueva&quot;" in …` o `"&quot;sin uso&quot;" in …`): el resto de lo que verifican (alta o baja, lista, anuncio) sigue cumpliéndose. Como la implementación actual es exactamente la regla rota (sin comillas), esta ejecución también es la evidencia de que los casos detectan su regla.

**Próximo paso:** agregar las comillas en los mensajes (aprobado por el autor) y registrar `Pruebas_FVerde_Inventario_23.md`.
