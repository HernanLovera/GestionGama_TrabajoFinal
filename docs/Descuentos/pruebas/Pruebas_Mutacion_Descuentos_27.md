# Pruebas — Mutación 27 — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: lo enviado se controla con formularios (D-413 a D-417), después de cerrar los huecos de la mutación 26 |
| **Código mutado** | El mismo de [Pruebas_Mutacion_Descuentos_26.md](Pruebas_Mutacion_Descuentos_26.md) |
| **Pruebas** | Todas las de `apps/descuentos/tests`, con CP-374 y CP-486 ajustados y CP-816 nuevo |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_27.md](Pruebas_FVerde_Descuentos_27.md) |
| **Método** | El de la mutación 26, con los mismos 20 mutantes. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **20** |
| Detectados | **19** |
| Sobreviven | **1** (equivalente) |

Los mismos resultados de la mutación 26, salvo los cuatro huecos, que ahora se detectan:

| Mutante | Prueba que lo detecta |
|---|---|
| F04 sin los valores por defecto | CP-816 (paso 1) |
| F05 los enlaces copian la dirección recibida | CP-816 (paso 4) |
| B01 la búsqueda de productos conserva los espacios | CP-374 (paso 6) |
| L03 aceptar la propuesta guarda aunque falte cargar | CP-486 (la ventana no muestra ningún error) |

## 2. El mutante que sobrevive

| Mutante | Análisis |
|---|---|
| L01 quitar acepta cualquier identificador | **Equivalente**, como en la mutación 26: si el identificador no está en la lista, no hay nada que quitar y la lista queda igual de todos modos. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/pautas_desc/m27/`).
