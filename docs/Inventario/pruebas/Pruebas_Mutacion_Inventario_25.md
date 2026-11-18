# Pruebas — Mutación 25 — Inventario

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de inventario: lo enviado se controla con formularios (D-418 a D-421) |
| **Código mutado** | `apps/inventario/forms.py` (`FiltroInventarioForm` y `datos_ocultos`) y las vistas `inventario.py`, `productos.py`, `umbral.py` y `formula.py` |
| **Pruebas** | Todas las de `apps/inventario/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_43.md](Pruebas_FVerde_Inventario_43.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **25** |
| Detectados | **22** |
| Sobreviven | **3** (1 equivalente) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| F01 un campo desconocido busca por código | Detectado | CP-176 |
| F02 la búsqueda conserva los espacios | Sobrevive | — |
| F03 una clasificación dada de baja filtra | Detectado | CP-175 |
| F04 una clasificación que no existe filtra | Detectado | CP-175 |
| F05 la cascada no controla el padre | Detectado | CP-174 |
| F06 una categoría dada de baja filtra | Detectado | CP-175 |
| F07 sin los valores por defecto | Detectado | CP-824 (paso 4) |
| I01 los enlaces copian la dirección recibida | Detectado | CP-824 (paso 5) |
| I02 los enlaces pierden las categorías | Sobrevive | — |
| I03 no filtra por marca, modelo ni tamaño | Detectado | CP-163 |
| D01 viajan los datos vacíos | Detectado | CP-822 |
| D02 viajan las casillas sin marcar | Detectado | CP-822 |
| D03 la casilla marcada viaja como True | Detectado | CP-822 (paso 2) |
| D04 las clasificaciones viajan por su nombre | Detectado | CP-187 |
| D05 los números con el formato del idioma | Detectado | CP-822 |
| P01 el alta confirma con lo recibido | Detectado | CP-822 |
| P02 &quot;Cancelar&quot; del alta no valida | Detectado | CP-817 |
| P03 &quot;Cancelar&quot; del alta muestra lo recibido | Detectado | CP-817 |
| P04 la modificación confirma con lo recibido | Detectado | CP-823 |
| P05 &quot;Cancelar&quot; de la modificación no valida | Detectado | CP-818 |
| P06 &quot;Cancelar&quot; de la modificación con los objetos validados | Sobrevive | — |
| P07 &quot;Cancelar&quot; del fraccionado no valida | Detectado | CP-820 |
| U01 el umbral confirma con lo recibido | Detectado | CP-823 (paso 3) |
| U02 &quot;Cancelar&quot; del umbral no valida | Detectado | CP-819 |
| M01 &quot;Cancelar&quot; de la fórmula no valida | Detectado | CP-821 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| P06 &quot;Cancelar&quot; de la modificación con los objetos validados | El formulario vuelve con los valores validados tal cual (la marca como objeto), sin pasarlos por `datos_ocultos`. | **Equivalente.** El formulario convierte por sí mismo la marca, el modelo, la categoría y el tamaño en su id al mostrarlos, así que la pantalla es la misma. |
| F02 la búsqueda conserva los espacios | La búsqueda de la lista no se recorta. | **Hueco.** D-419 dice que la búsqueda se usa sin los espacios de los extremos, pero ningún caso busca con espacios (CP-167 y CP-168 no lo hacen). |
| I02 los enlaces pierden las categorías | Los enlaces de las páginas no llevan la categoría ni las subcategorías elegidas. | **Hueco.** CP-824 (paso 5) pagina con el tipo y una marca inválida, pero sin una categoría elegida. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/pautas_inv/m1/`).
