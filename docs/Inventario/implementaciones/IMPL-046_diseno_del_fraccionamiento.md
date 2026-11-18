# IMPL-046: diseño nuevo del formulario de fraccionamiento

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas) |
| **Tipo de cambio** | Prueba reescrita, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (18/10/2026): diseño (con una imagen de referencia), prueba, D-138 e implementación |
| **Decisiones** | D-78, D-138 (actualizada) |
| **Pruebas** | CP-253 (4 casos) |
| **Documentación** | CU-25 pasos 2 y 3 |

---

## 1. Qué se resolvió

El autor pidió cambiar el diseño del formulario de fraccionamiento (IMPL-044), con una imagen de referencia: los renglones "Paquetes disponibles: N", "Contenido de cada paquete: …" y "Por cada paquete se obtienen …" no le gustaban. Además pidió que, al escribir la cantidad, se viera en tiempo real cuántos paquetes se fraccionan y cuánto se suma al fraccionado, como en la vista previa del factor de la fórmula de cálculo.

## 2. Decisiones del autor

| Tema | Decisión |
|---|---|
| Recuadro de datos | El producto "X" posee N paquetes disponibles para fraccionar (1 paquete disponible, en singular). Cada paquete contiene M unidades (o M kg). "Paquetes" y no "unidades" para el stock: la imagen es solo un ejemplo de cómo debe verse. |
| Cuenta | Debajo de "Paquetes a fraccionar": Se fraccionarán N paquetes y se sumarán M unidades (o kg) al producto "Y". Al abrir dice 0; se actualiza mientras se escribe, sea cual sea el valor, y la validación se hace recién al presionar "Aceptar". |
| Pruebas | CP-253 verifica el recuadro y la cuenta que arma el servidor; la actualización en tiempo real (JavaScript) la revisa el autor a mano. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Prueba | CP-253 reescrito (por unidades, por peso, por peso con decimales y con stock 1) y D-138 actualizada. Aprobados por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | Contra la plantilla anterior: **los 4 casos fallan**. | [Pruebas_FRoja_Inventario_33.md](../pruebas/Pruebas_FRoja_Inventario_33.md) |
| Implementación | Verificada primero en una copia, presentada al autor y aprobada. | — |
| Fase verde | **672 pasan, 0 fallan, 14 omitidas.** | [Pruebas_FVerde_Inventario_34.md](../pruebas/Pruebas_FVerde_Inventario_34.md) |
| Mutación | 7 mutaciones de la plantilla, **7 detectadas**; los 4 casos fallan con alguna de su regla. | [Pruebas_Mutacion_Inventario_16.md](../pruebas/Pruebas_Mutacion_Inventario_16.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `_modal_fraccionar.html` | Recuadro del paquete; campo "Paquetes a fraccionar"; la cuenta (armada en 0 por el servidor, con el contenido del paquete y la medida en atributos `data-`) y la función `actualizarCuenta()`, que la actualiza al escribir y al abrir el modal (por ejemplo, al volver con "Cancelar"). |
| `static/css/modales.css` | `.fraccionar-resumen` (borde fino con barra izquierda dorada, cantidades en dorado) y `.fraccionar-previa` (borde punteado, cantidades en verde), con el nombre de los productos resaltado (`strong.nombre`); reemplazan a los estilos anteriores. Comentario del botón de fraccionar actualizado (ya no va en los fraccionados). |
| `apps/inventario/tests/test_vistas_fraccionar.py` | CP-253 reescrito, con la ayuda de prueba `texto_visible()` (el texto que lee el usuario, sin etiquetas). |

## 5. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 34: 257 aprobados y 11 pendientes.

## 6. Pendiente

La revisión a mano, en el navegador, de la actualización de la cuenta mientras se escribe (por el autor).

## 7. Próximo paso

Paso 8: baja de productos (CU-03 y CU-06).
