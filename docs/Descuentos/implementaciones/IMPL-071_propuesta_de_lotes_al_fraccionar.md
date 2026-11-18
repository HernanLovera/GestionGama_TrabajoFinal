# IMPL-071: propuesta de lotes al fraccionar (paso 11c-2)

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos (DEP-07b, vistas de los lotes, URL y ventana de la propuesta); inventario (pantalla de fraccionar) |
| **Tipo de cambio** | Pruebas nuevas y una activada, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22 y 23/10/2026): decisiones, pruebas, implementación y refuerzo de CP-488 |
| **Decisiones** | D-256 a D-258 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) y D-259 (en [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-483 a CP-489 (descuentos); CP-490 a CP-492 y CP-268 (activada), en la pantalla de fraccionar del inventario |
| **Documentación** | CU-25, CU-91 secuencia alternativa 1, RNF-05, DEP-07b, DEP-07c; D-72, D-73, D-137, D-217, D-238, D-240, D-250, D-251 |

---

## 1. Qué se resolvió

Es la segunda parte del paso 11c (D-255). Cuando se fracciona un paquete cuyo fraccionado tiene descuento por expiración, se pide la carga de los lotes del fraccionado. Si de los lotes del paquete salió una propuesta (D-72), primero se muestra con "Aceptar" y "Cargar a mano" (CU-91, secuencia alternativa 1). Así se cierra D-137 del inventario y se activa CP-268, la última integración pendiente con descuentos al fraccionar.

## 2. Decisiones del autor

- **D-256.** Si la propuesta tiene lotes, DEP-07b la guarda en la sesión y devuelve la ventana de la propuesta. Si es una lista vacía, devuelve la carga automática.
- **D-257. La ventana de la propuesta.**
  - El título es "Lotes propuestos para N".
  - La nota dice "Se generaron a partir de los lotes del paquete fraccionado." y la línea siguiente, "La propuesta carga X de las Y unidades por cargar.".
  - Muestra solo los lotes propuestos.
  - Tiene "Aceptar" y "Cargar a mano", sin cruz.
- **D-258.**
  - "Aceptar" suma la propuesta a los lotes que ya tiene el fraccionado; los de la misma fecha se juntan en uno.
  - Si así quedan cargadas todas las unidades, guarda. Si no, abre la carga automática con la propuesta ya agregada.
  - "Cargar a mano" descarta la propuesta.
- **D-259 (inventario).** La pantalla de fraccionar llama a DEP-07b con el fraccionado y la propuesta.
  - Con una dirección, lleva a esa ventana; con `None`, recarga.
  - Si el pedido falla, el fraccionamiento no se deshace y se avisa: "No se pudo solicitar la carga de lotes de "X". Puede cargarlos desde la pantalla de descuentos.".

En "Cambios a realizar en la documentación del TF" se agregan dos filas:

- **CU-91, secuencia alternativa 1:** "cancela" pasa a "elige cargar a mano"; además, si la propuesta no carga todo, se continúa en el paso 3 con ella agregada.
- **CU-25, postcondición:** se agrega que se inicia la carga de los lotes del fraccionado.

En Dependencias se actualizan DEP-07b y la lista de pruebas.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 10 CP nuevos y CP-268 activada, en los dos documentos de pantallas. Aprobados por el autor. | Sección 18 de descuentos; sección 17 de inventario |
| Fase roja | En una copia con piezas vacías: las direcciones de la propuesta vacías y la importación de DEP-07b en la pantalla de fraccionar, que no se usa. **16 casos fallan por su regla** y pasan los 4 de lo que ya funcionaba. | [Pruebas_FRoja_Descuentos_17.md](../pruebas/Pruebas_FRoja_Descuentos_17.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1149 pasan, 0 fallan, 7 omitidas**. Se repitió después del refuerzo de CP-488. | [Pruebas_FVerde_Descuentos_16.md](../pruebas/Pruebas_FVerde_Descuentos_16.md) |
| Mutación | 14 mutaciones, 14 detectadas. En la primera corrida M06 sobrevivió y CP-488 se reforzó con una propuesta que no carga todo, con aprobación del autor (ver la conclusión del registro). | [Pruebas_Mutacion_Descuentos_16.md](../pruebas/Pruebas_Mutacion_Descuentos_16.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/servicios.py` | DEP-07b, con una propuesta que tiene lotes, la guarda con `guardar_propuesta` y devuelve `propuesta_lotes`. |
| `apps/descuentos/views/lotes.py` | Las ayudas `guardar_propuesta` y `leer_propuesta` y las vistas `propuesta_lotes` y `aceptar_propuesta` (detalle debajo de la tabla). |
| `_modal_propuesta_lotes.html` (nueva) | La ventana de la propuesta. |
| `apps/descuentos/urls.py` | `expiracion/<pk>/lotes/propuesta/` y `.../propuesta/aceptar/`. |
| `apps/inventario/views/productos.py` | `aplicar_fraccionar` usa la propuesta que devuelve `fraccionar()` y llama a DEP-07b; si falla, muestra el aviso. |
| Pruebas | `test_servicios.py` (CP-483), `test_vistas_lotes.py` (sección 18) y `apps/inventario/tests/test_vistas_fraccionar.py` (sección 17). |

`aceptar_propuesta` arma la lista sumando la propuesta a los lotes guardados y la guarda como la de la carga automática, con lo que la propuesta se descarta. Si faltan unidades, muestra esa carga. Si no faltan, sigue por `aplicar_lotes`, la misma vista de "Confirmar". Las ayudas y las vistas nuevas las aprobó el autor.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1149 pasan, 0 fallan, 7 omitidas** (fase verde 16). |
| Verificación manual | A cargo del autor. Con un paquete expirable fraccionable y su fraccionado con descuento, y el paquete con lotes cargados, fraccionar debe abrir la propuesta. Hay que probar "Aceptar", "Cargar a mano" y una propuesta que no carga todo, que se da cuando el paquete tiene unidades sin cargar. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-483 a CP-492 y CP-268 quedan aprobados a partir de la fase verde 16. Con esto no queda ninguna prueba omitida del módulo de descuentos. Las 7 omitidas del proyecto son integraciones con módulos que todavía no existen.

## 7. Próximo paso

Pasos 12 a 15 del plan. El 12 (CU-97, ver los lotes) quedó cubierto en buena parte por 11b. Antes del paso 14 hay que resolver la contradicción entre CU-93/RNF-05 y D-163: la baja manual solo se permite si el descuento no se usó en ventas.
