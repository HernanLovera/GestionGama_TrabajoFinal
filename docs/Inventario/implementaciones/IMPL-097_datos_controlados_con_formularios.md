# IMPL-097: lo enviado se controla con formularios en inventario

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de inventario (formularios y vistas: la lista, el alta y la modificación de productos, el umbral, el fraccionado y la fórmula) |
| **Tipo de cambio** | Corrección de las pautas del autor (segunda parte de la corrección general, después de descuentos en IMPL-096): decisiones, pruebas nuevas y ajustadas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07/11/2026): las decisiones, las pruebas, la implementación y el cierre de los huecos de la mutación 25 |
| **Decisiones** | D-418 a D-421 (en [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-817 a CP-824 (sección 23, nuevos); CP-167 (paso 5) y CP-824 (paso 5, con la categoría) ajustados |
| **Documentación** | CU-01, CU-02, CU-05, CU-15 a CU-22, CU-24, CU-25, CU-26; las pautas del autor (04/11/2026) |

---

## 1. Qué se resolvió

**El problema.** Varias vistas de inventario usaban directamente lo que enviaba el navegador (`request.POST` y `request.GET`):
- para filtrar la lista y armar los enlaces de las páginas;
- para reenviar los datos ocultos hasta "Confirmar" en el alta, la modificación y el umbral;
- para volver al formulario con "Cancelar" en el alta, la modificación, el umbral, el fraccionado y la fórmula.

Un dato alterado a mano podía volver a la pantalla o viajar oculto sin validar. Un carácter nulo en un filtro hacía fallar la lista.

**La solución.** Todo lo que envía el navegador lo controla un formulario de `forms.py`, y la vista usa solo los datos validados. Lo que las pantallas ya hacían no cambia; lo nuevo es qué pasa si un dato llega alterado:
- **la lista:**
  - un filtro que no se puede validar toma su valor por defecto, sin error, y los demás se conservan;
  - los enlaces de las páginas llevan solo los filtros validados;
  - un tipo o un estado desconocidos siguen sin mostrar ningún producto (decisión del autor, igual que en ventas);
- **las confirmaciones:** los datos ocultos son los validados. Por ejemplo, el código viaja en mayúsculas, "040" viaja como 40, la marca viaja por su id y un dato inventado no viaja;
- **"Cancelar":** valida lo recibido; con datos alterados, vuelve al formulario con el error en el dato.

**Quedan como están, por decisión del autor:**
- los controles comunes que revisan el estado del producto antes de abrir una ventana;
- los avisos que solo informan: la advertencia del fraccionado y la pregunta por la reposición del umbral;
- el número de página (`page`).

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-418 | Todo lo que envía el navegador lo controla un formulario de `forms.py`, y la vista usa solo los datos validados. Lo que hoy hacen las pantallas no cambia. |
| D-419 | `FiltroInventarioForm` controla los filtros de la lista, con el comportamiento actual. Un filtro que no se puede validar toma su valor por defecto, y los enlaces de las páginas llevan solo lo validado. |
| D-420 | Las confirmaciones llevan los datos validados; en el alta y la modificación los arma `datos_ocultos(form)` (opción a). |
| D-421 | "Cancelar" valida en el alta, la modificación, el umbral, el fraccionado y la fórmula. |

**En las respuestas y la revisión, el autor:**
- decidió que un tipo o un estado desconocidos sigan dando la lista vacía, como hoy y como en ventas;
- eligió una sola función, `datos_ocultos(form)`, en lugar de un método repetido en cada formulario, después de preguntar por qué en descuentos no había hecho falta;
- aprobó las decisiones, los casos, la implementación (también quitar `querystring_sin_pagina`) y el cierre de los huecos de la mutación 25.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Fallan 27 de 35 ejecuciones; las otras 8 verifican lo que la lista ya hacía. | [Pruebas_FRoja_Inventario_42.md](../pruebas/Pruebas_FRoja_Inventario_42.md) |
| Implementación | Verificada en una copia: suite, `check`, `makemigrations --check` y hooks. Aprobada y aplicada. | — |
| Fase verde | **2034 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Inventario_43.md](../pruebas/Pruebas_FVerde_Inventario_43.md) |
| Mutación | **22 de 25 detectados.** P06 es equivalente; F02 y I02 muestran huecos. | [Pruebas_Mutacion_Inventario_25.md](../pruebas/Pruebas_Mutacion_Inventario_25.md) |
| Fase roja de los huecos | CP-167 y CP-824 fallan con F02 e I02. | [Pruebas_FRoja_Inventario_43.md](../pruebas/Pruebas_FRoja_Inventario_43.md) |
| Fase verde | **2035 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Inventario_44.md](../pruebas/Pruebas_FVerde_Inventario_44.md) |
| Mutación | **24 de 25 detectados.** Sobrevive solo P06, equivalente. | [Pruebas_Mutacion_Inventario_26.md](../pruebas/Pruebas_Mutacion_Inventario_26.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/forms.py` | **`FiltroInventarioForm`** (nuevo), con `clean_campo`, `clean` (marca, modelo y tamaño activos; la cascada de categorías) y `filtros()`.<br>**`datos_ocultos(form)`** (nueva): los datos validados como viajan ocultos. |
| `apps/inventario/views/inventario.py` | Los filtros salen del formulario y los enlaces de las páginas se arman con ellos. Se quitan `leer_filtros`, `leer_categorias`, `buscar_categoria` y `querystring_sin_pagina`. `aplicar_filtros` ya no controla marca, modelo y tamaño, que llegan validados. |
| `apps/inventario/views/productos.py` | Las confirmaciones del alta y la modificación usan `datos_ocultos(form)`. "Cancelar" valida en el alta, la modificación y el fraccionado. |
| `apps/inventario/views/umbral.py` | La confirmación lleva el umbral validado y "Cancelar" valida. |
| `apps/inventario/views/formula.py` | "Cancelar" valida. |
| Pruebas | **Clases nuevas de la sección 23:**<br>• `TestDatosControladosAlta`;<br>• `TestDatosControladosModificar`;<br>• `TestDatosControladosUmbral`;<br>• `TestDatosControladosFraccionar`;<br>• `TestDatosControladosFormula`;<br>• `TestFiltrosAlterados`.<br>**Ajustes:** CP-167 (paso 5) y CP-824 (paso 5, con la categoría). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes (no hay migraciones). |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **2035 pasan, 6 omitidas, ninguna falla.** |
| Base real | No se modificó. |
| Verificación manual | A cargo del autor. Hay que probar:<br>• filtrar la lista, también por categoría, y pasar de página;<br>• dar de alta un producto y usar "Cancelar" en la confirmación;<br>• modificar un empaquetado y un fraccionado;<br>• modificar el umbral;<br>• fraccionar;<br>• modificar la fórmula.<br>Todo tiene que verse igual que antes. |

## 6. Para tener en cuenta

- **La corrección general queda hecha en descuentos e inventario.** Ventas se corrige después, junto con el módulo de clientes:
  - `quitar_producto`, `orden_del_cajero`, `simular_pago` y `procesar_aviso`;
  - los datos que el registro vuelve a mostrar;
  - los filtros de la lista de ventas.
- **Siguiente:** el módulo de clientes.
