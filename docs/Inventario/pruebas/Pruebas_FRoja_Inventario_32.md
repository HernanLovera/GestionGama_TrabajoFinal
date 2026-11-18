# Pruebas — Fase roja 32 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento. Casos que la [verificación por mutación 14](Pruebas_Mutacion_Inventario_14.md) mostró sin cubrir |
| **Pruebas** | `apps/inventario/tests/test_vistas_fraccionar.py`: CP-253 ampliado con un paquete de 12,5 kg y CP-257 con 1 paquete |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 16) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_32.md](Pruebas_FVerde_Inventario_32.md) |
| **Cambios en el proyecto** | Con la aprobación del autor, CP-253 suma un paquete por peso de 12,5 kg (la coma decimal, D-138) y CP-257 la confirmación de 1 paquete (el singular, D-135). El estado inicial se reprodujo en una copia. |

---

## 1. Método

Las reglas ya estaban implementadas (paso 7). Para ver los casos nuevos fallar como al empezar con TDD, en una copia se rompieron con las mismas mutaciones que no se detectaban en la verificación 14: M22 (las cantidades con decimales se muestran con punto) y M31 (la confirmación dice "1 paquetes"). Igual que en las fases rojas 21, 26 y 29.

**Ejecución** (en la copia, base de prueba `test_gamagestion_roja32`): `pytest apps/inventario/tests/test_vistas_fraccionar.py -k "test_formulario_con_los_datos_del_paquete or test_guardar_pide_confirmacion_sin_fraccionar" --no-migrations --create-db`.

## 2. Resultado

| CP | Caso | Caso nuevo | Resultado | Error obtenido |
|---|---|---|---|---|
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]` | nuevo | FALLÓ | `assert 'contenido de cada paquete: 12,5 kg' in '\n\n<div class="modal-fondo">\n <div class="modal-caja modal-caja-angost…` |
| CP-257 | `test_guardar_pide_confirmacion_sin_fraccionar[1-fraccionar 1 paquete de "caja de clavos 2 pulgadas"]` | nuevo | FALLÓ | `assert 'fraccionar 1 paquete de &quot;caja de clavos 2 pulgadas&quot;' in '\n\n<div class="modal-fondo" id="modal-confir…` |
| CP-253 | `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | ya existía | PASÓ | — |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]` | ya existía | PASÓ | — |
| CP-257 | `test_guardar_pide_confirmacion_sin_fraccionar[2-fraccionar 2 paquetes de "caja de clavos 2 pulgadas"]` | ya existía | PASÓ | — |

Los dos casos nuevos **fallan por su regla**; los que ya existían siguen pasando: sus reglas no se tocaron.

**Próximo paso:** las reglas ya están implementadas, así que la fase verde es la suite completa en el proyecto (`Pruebas_FVerde_Inventario_33.md`).
