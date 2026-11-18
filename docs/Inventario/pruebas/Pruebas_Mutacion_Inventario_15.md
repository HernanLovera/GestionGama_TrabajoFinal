# Pruebas: verificación por mutación, Inventario, ejecución 15

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento. Las mutaciones que no se detectaban en la verificación 14 |
| **Pruebas** | `apps/inventario/tests/test_vistas_fraccionar.py`, con CP-253 y CP-257 ampliados |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 16) |
| **Fase roja** | [Pruebas_FRoja_Inventario_32.md](Pruebas_FRoja_Inventario_32.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_14.md](Pruebas_Mutacion_Inventario_14.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

Se repitieron, en una copia del proyecto con los casos ampliados (base de prueba `test_gamagestion_mutacion15`; línea base: 83 casos pasan y 1 se omite), las mutaciones de la verificación 14 que quedaron sin detectar por falta de un caso, con el mismo catálogo.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M22 | las cantidades con decimales se muestran con punto | CP-253 | `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]` | Detectada |
| M31 | la confirmación dice "1 paquetes" con un paquete | CP-257 | `test_guardar_pide_confirmacion_sin_fraccionar[1-fraccionar 1 paquete de "caja de clavos 2 pulgadas"]` | Detectada |

## 3. Las demás mutaciones no detectadas en la verificación 14 (decisión del autor)

| Mutación | Decisión |
|---|---|
| M42 ("1 unidad" en el detalle) | Ya no aplica: se quitó ese singular de la implementación, porque no tiene sentido fraccionar un paquete de una sola unidad. |
| M38 y M49 | Se aceptan como equivalentes: "Confirmar" controla la cantidad en el formulario y en el modelo, y cualquiera de los dos muestra el error en el campo. CP-266 verifica ese comportamiento, que queda garantizado por los dos lados. |

## 4. Conclusión

- **M22 y M31 ahora se detectan**, por los casos nuevos de su regla.
- Con la verificación 14, quedan detectadas todas las mutaciones del paso 7, salvo las dos equivalentes aceptadas (M38 y M49); M42 ya no aplica.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion15/catalogo.py`, `mutacion15/ejecutar.py`, `mutacion15/base.xml`, `mutacion15/res_M22.xml`, `mutacion15/res_M31.xml` y `mutacion15/resultados.json`.
