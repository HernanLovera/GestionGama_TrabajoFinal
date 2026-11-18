# Pruebas — Mutación 26 — Inventario

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de inventario: lo enviado se controla con formularios (D-418 a D-421), después de cerrar los huecos de la mutación 25 |
| **Código mutado** | El mismo de [Pruebas_Mutacion_Inventario_25.md](Pruebas_Mutacion_Inventario_25.md) |
| **Pruebas** | Todas las de `apps/inventario/tests`, con CP-167 y CP-824 ajustados |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_44.md](Pruebas_FVerde_Inventario_44.md) |
| **Método** | El de la mutación 25, con los mismos 25 mutantes. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **25** |
| Detectados | **24** |
| Sobreviven | **1** (equivalente) |

Los mismos resultados de la mutación 25, salvo los dos huecos, que ahora se detectan:

| Mutante | Prueba que lo detecta |
|---|---|
| F02 la búsqueda conserva los espacios | CP-167 (paso 5) |
| I02 los enlaces pierden las categorías | CP-824 (paso 5) |

## 2. El mutante que sobrevive

| Mutante | Análisis |
|---|---|
| P06 &quot;Cancelar&quot; de la modificación con los objetos validados | **Equivalente**, como en la mutación 25: el formulario convierte por sí mismo las clasificaciones en su id al mostrarlas, así que la pantalla es la misma. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/pautas_inv/m2/`).
