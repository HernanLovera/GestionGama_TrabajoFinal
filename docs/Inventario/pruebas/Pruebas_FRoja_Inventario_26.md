# Pruebas — Fase roja 26 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 3, alta de producto. Pruebas que cubren las reglas que la [verificación por mutación 8](Pruebas_Mutacion_Inventario_8.md) mostró sin un caso propio |
| **Pruebas** | `apps/inventario/tests/test_vistas_alta_producto.py`: un paso nuevo en CP-184 y seis datos nuevos en CP-192 (7 casos) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 11) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_26.md](Pruebas_FVerde_Inventario_26.md) |
| **Cambios en el proyecto** | Con la aprobación del autor: CP-184 envía también "Cancelar" sin el permiso, y CP-192 suma seis datos inválidos. El estado inicial se reprodujo en una copia. |

Este documento incluye **solo los casos nuevos**.

---

## 1. Método

Las siete reglas ya estaban implementadas (paso 3). Para ver los casos nuevos fallar como al empezar con TDD, en una copia del proyecto se rompieron las siete a la vez, con las mismas mutaciones que no se detectaban en la verificación 8 (M12 y M44 a M49). Igual que en la fase roja 21.

**Ejecución** (en la copia, base de prueba `test_gamagestion_roja26`): `pytest apps/inventario/tests/test_vistas_alta_producto.py -k "test_sin_el_permiso_de_alta or test_un_dato_invalido_se_informa_en_su_campo" --no-migrations --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **7** |
| Fallaron | **7**, cada uno por la regla rota |
| Pasaron | **0** |

Los 9 casos de CP-192 que ya existían siguen pasando en la copia: sus reglas no se tocaron.

## 3. Resultado por caso

| CP | Caso | Regla rota en la copia | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-184 | `test_sin_el_permiso_de_alta` | M12: "Cancelar" controla el permiso de alta | FALLÓ | `assert 'no tiene acceso' in '\n\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-ancha" role="dialog" ar…` |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-cod_fraccionable]` | M44: el código del fraccionado debe ser distinto del código del paquete | FALLÓ | `KeyError: 'form'` |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-cod_fraccionable]` | M45: no se carga un código de fraccionado en un producto no fraccionable (D-57) | FALLÓ | `KeyError: 'form'` |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios11-cant_paquete]` | M46: si se mide por unidades, el contenido por paquete es entero | FALLÓ | `KeyError: 'form'` |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios12-precio_compra]` | M47: el precio de venta resultante no supera el máximo (D-59) | FALLÓ | `KeyError: 'form'` |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios13-cant_reposicion]` | M48: la cantidad de reposición es mayor a cero | FALLÓ | `KeyError: 'form'` |
| CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios14-cant_stock]` | M49: el stock no puede ser negativo | FALLÓ | `KeyError: 'form'` |

**Próximo paso:** como las reglas ya están implementadas, la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Inventario_27.md`).
