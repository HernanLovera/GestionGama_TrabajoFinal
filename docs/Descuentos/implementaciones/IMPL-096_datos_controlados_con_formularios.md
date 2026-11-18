# IMPL-096: lo enviado se controla con formularios en descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos (formularios y vistas: la lista, el alta y la modificación por plazo, la modificación por expiración y los lotes) |
| **Tipo de cambio** | Corrección de las pautas del autor (primera parte de la corrección general: descuentos; después, inventario): decisiones, pruebas nuevas y ajustadas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07/11/2026): las decisiones, las pruebas, la implementación y el cierre de los huecos de la mutación 26 |
| **Decisiones** | D-413 a D-417 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)); D-414 ampliada al cerrar los huecos |
| **Pruebas** | CP-810 a CP-816 (sección 21, nuevos); CP-374 (paso 6) y CP-486 (sin error) ajustados |
| **Documentación** | CU-87, CU-88, CU-91, CU-92, CU-94, CU-95; las pautas del autor (04/11/2026) |

---

## 1. Qué se resolvió

**El problema.** Varias vistas de descuentos leían directamente lo que enviaba el navegador (`request.POST` y `request.GET`):
- para filtrar la lista y armar los enlaces de las páginas;
- para buscar y agregar productos en el alta por plazo;
- para reenviar los datos ocultos hasta "Confirmar" y volver con "Cancelar";
- para quitar un lote y controlar lo que falta cargar.

Eso no cumple las pautas del autor: un dato alterado a mano podía volver a la pantalla o viajar oculto sin validar, y había controles en la vista en lugar del formulario.

**La solución.** Todo lo que envía el navegador lo controla un formulario de `forms.py`, y la vista usa solo los datos validados. Lo que las pantallas ya hacían no cambia; lo nuevo es qué pasa si un dato llega alterado:
- **la lista:** un filtro desconocido o que no se puede validar toma su valor por defecto, sin error, y los enlaces de las páginas llevan solo los filtros validados;
- **el alta por plazo:** la búsqueda se usa sin los espacios de los extremos, y de la lista de productos recibida se descarta lo que no es un producto válido, sin repetir;
- **las confirmaciones:** los datos ocultos son los validados (por ejemplo, "025" viaja como 25 y "1/1" como 01/01), y los que el formulario no tiene no viajan;
- **"Cancelar":** valida lo recibido; con datos alterados, vuelve al formulario con el error en el dato;
- **los lotes:** quitar un lote que no está en la lista no hace nada, como antes, y el control de lo que falta cargar pasa al formulario.

**Quedan como están, por decisión del autor:**
- los controles comunes que revisan el estado del descuento antes de abrir una ventana;
- los avisos que solo informan;
- el número de página (`page`).

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-413 | Todo lo que envía el navegador lo controla un formulario de `forms.py`, y la vista usa solo los datos validados. Lo que hoy hacen las pantallas no cambia. |
| D-414 | `FiltroDescuentosForm` controla la pestaña, el estado y la búsqueda. Un filtro que no se puede validar toma su valor por defecto, y los enlaces de las páginas llevan solo los filtros validados. |
| D-415 | `BuscarProductoForm` y `AgregarProductoPlazoForm` controlan la búsqueda, el producto elegido y la lista del alta. |
| D-416 | Las confirmaciones llevan los datos validados, y "Cancelar" valida. |
| D-417 | `QuitarLoteForm` y `CargaDeLotesForm` controlan el lote que se quita y lo que falta cargar. |

**En las respuestas y la revisión, el autor:**
- limitó la corrección a descuentos y después inventario; ventas se corrige junto con el módulo de clientes;
- decidió dejar como están los controles comunes, los avisos que solo informan, `page` y `?sesion_vencida`;
- confirmó que se mantiene el comportamiento actual ante un dato desconocido;
- aprobó los nombres de los formularios y métodos nuevos, y que "Cancelar" valide como en la anulación de ventas;
- aprobó cerrar los huecos de la mutación 26 con CP-816 y los ajustes de CP-374 y CP-486.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Fallan 13 de 14 ejecuciones; CP-815 ya pasa, porque verifica lo que la vista ya hacía. | [Pruebas_FRoja_Descuentos_27.md](../pruebas/Pruebas_FRoja_Descuentos_27.md) |
| Implementación | Verificada en una copia: suite, `check`, `makemigrations --check` y hooks. Aprobada y aplicada. | — |
| Fase verde | **1994 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Descuentos_26.md](../pruebas/Pruebas_FVerde_Descuentos_26.md) |
| Mutación | **15 de 20 detectados.** L01 es equivalente; F04, F05, B01 y L03 muestran huecos. | [Pruebas_Mutacion_Descuentos_26.md](../pruebas/Pruebas_Mutacion_Descuentos_26.md) |
| Fase roja de los huecos | CP-816, CP-374 y CP-486 fallan con F04, F05, B01 y L03. | [Pruebas_FRoja_Descuentos_28.md](../pruebas/Pruebas_FRoja_Descuentos_28.md) |
| Fase verde | **1999 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Descuentos_27.md](../pruebas/Pruebas_FVerde_Descuentos_27.md) |
| Mutación | **19 de 20 detectados.** Sobrevive solo L01, equivalente. | [Pruebas_Mutacion_Descuentos_27.md](../pruebas/Pruebas_Mutacion_Descuentos_27.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/forms.py` | **Formularios nuevos:** `FiltroDescuentosForm` (con `filtros()`), `BuscarProductoForm`, `AgregarProductoPlazoForm`, `QuitarLoteForm` y `CargaDeLotesForm`.<br>**Métodos nuevos de `DescPorPlazoForm`:** `productos_elegidos()` y `datos_validados()`.<br>**Funciones que pasaron de las vistas:** `productos_elegidos` y `unidades_por_cargar`. |
| `apps/descuentos/views/descuentos.py` | Los filtros y los enlaces de las páginas salen de `FiltroDescuentosForm`. |
| `apps/descuentos/views/plazo.py` | La búsqueda, el producto elegido, los datos ocultos y "Cancelar" usan los formularios. Se quitan `_productos_elegidos`, `_contexto_plazo` y la importación de `Producto`. |
| `apps/descuentos/views/expiracion.py` | Los datos ocultos y "Cancelar" de la modificación usan el formulario. |
| `apps/descuentos/views/lotes.py` | Quitar un lote usa `QuitarLoteForm`; confirmar y aceptar la propuesta usan `CargaDeLotesForm`. |
| Pruebas | **Clases nuevas:**<br>• `TestDatosControladosAltaPlazo` (`test_vistas_alta_plazo.py`);<br>• `TestDatosControladosModificarPlazo` (`test_vistas_modificar_plazo.py`);<br>• `TestDatosControladosModificarExpiracion` (`test_vistas_modificar_expiracion.py`);<br>• `TestFiltrosAlterados` (`test_vistas_descuentos.py`).<br>**Ajustes:**<br>• el paso 6 de CP-374;<br>• la verificación nueva de CP-486 (`test_vistas_lotes.py`). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes (no hay migraciones). |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **1999 pasan, 6 omitidas, ninguna falla.** |
| Base real | No se modificó. |
| Verificación manual | A cargo del autor: filtrar y paginar la lista, dar de alta y modificar un descuento por plazo (con "Cancelar" en la confirmación), modificar uno por expiración y modificar lotes (quitar, confirmar y aceptar una propuesta). Todo tiene que verse igual que antes. |

## 6. Para tener en cuenta

- **Siguiente:** la misma corrección en inventario:
  - el alta y la modificación de productos (datos ocultos y "Cancelar");
  - el umbral;
  - "Cancelar" del fraccionado y de la fórmula;
  - los filtros de la lista, con las categorías.
- **Ventas** se corrige después, junto con el módulo de clientes.
