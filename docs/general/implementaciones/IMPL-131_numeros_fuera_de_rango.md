# IMPL-131: Los números fuera de rango

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulos** | Inventario, descuentos y ventas |
| **Tipo de cambio** | Corrección encontrada por el autor al recorrer las pantallas, con pruebas (TDD) |
| **Aprobado por** | Autor del proyecto: los topes y los mensajes (D-699 a D-703), el tope de 4.380 días de anticipación, dejar esos campos de descuentos como `PositiveSmallIntegerField` (anotando el cambio pendiente en el modelo relacional), los defaults de inventario (D-704), la aplicación con las migraciones en la base y el hueco de la mutación |
| **Decisiones** | D-699 (inventario, pantallas), D-700 y D-704 (inventario, modelos), D-701 (descuentos, modelos), D-702 (descuentos, pantallas), D-703 (ventas, pantallas) |
| **Pruebas** | CP-1304 a CP-1312 |
| **Registros** | [Fase roja](../../Inventario/pruebas/Pruebas_FRoja_Rangos_1.md), [fase verde](../../Inventario/pruebas/Pruebas_FVerde_Rangos_1.md), [mutación](../../Inventario/pruebas/Pruebas_Mutacion_Rangos_1.md) |

---

## 1. Qué se resolvió

- **El problema:** un precio de compra de 31 cifras rompía la pantalla de la modificación de un producto (`InvalidOperation` al calcular el precio de venta). Una revisión en una copia encontró lo mismo en el alta y en la cantidad de una venta, y otros campos que pasaban el formulario y terminaban con el mensaje genérico de Django ("Asegúrese de que no existan en total más de 10 dígitos") o, en el caso de la ganancia, sin ningún error en el formulario.
- **El arreglo:** cada número que se escribe tiene el tope de su columna en la base, controlado en el formulario y con un mensaje propio:

| Campo | Tope | Mensaje |
|---|---|---|
| Precio de compra (alta y modificación) | 99.999.999,99 | "El precio de compra no puede superar 99.999.999,99." |
| Contenido por paquete (alta) | 99.999.999,99 | "El contenido por paquete no puede superar 99.999.999,99." |
| Stock (alta) | 99.999.999 | "El stock no puede superar 99.999.999." |
| Umbral mínimo (alta y ventana del umbral) | 2.147.483.647 | "El umbral mínimo no puede superar 2.147.483.647." |
| Cantidad de reposición (alta y modificación) | 2.147.483.647 | "La cantidad de reposición no puede superar 2.147.483.647." |
| Ganancia de la fórmula | 2.147.483.647 | "La ganancia no puede superar 2.147.483.647." |
| Días de anticipación (modelo y los dos formularios por expiración) | 4.380 | "Los días de anticipación no pueden superar 4.380." |
| Cantidad que se agrega a una venta | 999.999,99 | "La cantidad no puede superar 999.999,99." |
| Subtotal de la venta, al agregar | 99.999.999,99 | "El total de la venta supera el máximo permitido." |

- Los modelos de inventario tienen los mismos mensajes, para lo que no pasa por un formulario, y su validación ya no calcula el precio de venta con un precio de compra fuera de tope.
- Lo cargado que reenvía la ventana de ventas con una cantidad fuera de tope se trata como alterado.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/forms.py` | Topes y mensajes en la fórmula, la ventana del umbral, la modificación y el alta. |
| `apps/inventario/models.py` | Mensajes de los topes; `clean()` solo calcula el precio de venta con un precio de compra dentro del tope. |
| `apps/inventario/migrations/0008_topes_de_los_numeros.py` | Los mensajes nuevos (sin cambios en las tablas). |
| `apps/descuentos/models.py` | `dias_anticipacion` con el tope de 4.380. |
| `apps/descuentos/forms.py` | El mismo tope en los dos formularios por expiración. |
| `apps/descuentos/migrations/0006_dias_de_anticipacion_hasta_4380.py` | El validador nuevo (sin cambios en las tablas). |
| `apps/ventas/forms.py` | El tope de la cantidad al agregar y al leer lo cargado. |
| `apps/ventas/models.py` | `Venta.armar` rechaza un subtotal que pasa el máximo. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto | **2731 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Mutación | 21 de 21 detectados, con el hueco de V05 cerrado; D03 en el alta manual, equivalente. |

## 4. Para tener en cuenta

- **Migraciones aplicadas en la base real**, con el respaldo previo `respaldos/gamagestion_antes_topes_20261112.dump`.
- **Cambios pendientes en el modelo relacional** (anotados en `Cambios_pendientes_documentacion.md`): los cinco atributos de descuentos que en el modelo relacional deben pasar a `smallint`, los días de anticipación de 2 a 4.380 y los defaults de D-704.
- **Respaldo de los archivos originales:** `scratchpad/respaldo_rangos`.
