# IMPL-030: casos en el borde exacto (precio de venta máximo y fraccionar todo el stock)

| | |
|---|---|
| **Fecha** | 15/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas: dos casos nuevos dentro de CP existentes. **No se modificó `models.py`.** |
| **Aprobado por** | Autor del proyecto (15/10/2026), opción (a) para los dos hallazgos |
| **Origen** | Hallazgos 1 y 2 de [Pruebas_Mutacion_Inventario_2](../pruebas/Pruebas_Mutacion_Inventario_2.md) |
| **Pruebas** | CP-114 (3 casos, antes 2) y CP-72 (2 casos, antes 1) |
| **Documentación** | CU-01 paso 6; CU-25 pasos 5-7; CO-29; RF-06; MR (precio_venta number(12,2)); D-59, D-69 |

---

## 1. Problema

La verificación por mutación encontró dos reglas cuyo borde exacto no lo probaba ningún caso. El código las cumplía, pero ninguna prueba habría fallado si alguien cambiaba `>` por `>=`:

| Hallazgo | Mutación no detectada | Por qué |
|---|---|---|
| 1 | N18: el precio de venta **igual** al máximo (9.999.999.999,99) se rechaza | Los casos válidos de CP-114 (…998,00) y CP-116 (…999,00) quedan por debajo del máximo. |
| 2 | N39: descontar una cantidad **igual** al stock se rechaza | Los casos válidos fraccionan 35 o 3 de 40; los inválidos, 41. |

## 2. Qué se hizo

### 2.1 CP-114 (`test_precio_de_venta_fuera_de_rango`)

- **El problema de la fórmula actual:** con factor 200, el precio de venta siempre termina en centavos pares, así que ningún precio de compra da exactamente el máximo.
- **El caso nuevo:** usa factor 101 (IVA 21 %, ganancia 9.979 %). Con un precio de compra de 99.009.900,99, el resultado es 99.009.900,99 × 101 = 9.999.999.999,99, exacto y sin redondeo.
- **La ganancia pasa a los pasos:** como cambia según el caso, se parametriza junto con el precio. Por eso la precondición quedó solo con "IVA 21 %", y cada paso indica la ganancia.
- **Lectura de la base:** el caso válido ahora vuelve a leer el producto de la base antes de comparar, para confirmar que el precio de venta máximo **se guardó**, no solo que se calculó.

### 2.2 CP-72 (`test_descontar_stock`)

Se parametrizó con un segundo caso: descontar los 40 paquetes de CLV001. Devuelve 4000 unidades, y el producto queda con stock 0 y estado "Sin stock".

### 2.3 Documentación del proyecto

- **Documento de pruebas:** se actualizaron la descripción, el tipo (valores límite, en CP-72), los pasos y el resultado esperado de CP-72 y CP-114. Se regeneró con el generador del área temporal y se verificó con `diff` que solo cambiaron esos dos casos.
- **[Pruebas_Mutacion_Inventario_2](../pruebas/Pruebas_Mutacion_Inventario_2.md):** los hallazgos quedan marcados como corregidos, y se agregó la sección 8 con la nueva verificación.

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Antes de aplicar, en la copia del proyecto | Los casos nuevos pasan. N18 hace fallar solo el caso nuevo de CP-114 (`ValidationError` en `precio_compra`) y N39, solo el caso nuevo de CP-72 (`ValidationError` en `cantidad_a_fraccionar`). |
| Fase verde 18 ([Pruebas_FVerde_Inventario_18](../pruebas/Pruebas_FVerde_Inventario_18.md)) | **292 pasan** (antes 290), 0 fallan, 12 omitidas. |

**Fase roja.** Los dos casos nuevos pasan desde el principio, porque el código ya cumplía la regla. Su fase roja es la de la mutación: fallan, con el error que corresponde, en cuanto se rompe la regla que verifican.

## 4. Problemas encontrados

| Problema | Solución |
|---|---|
| Con el factor 200 de CP-114, ningún precio de compra da exactamente el máximo. | El caso nuevo usa factor 101, y la ganancia pasó de la precondición a los pasos. |
| Los generadores de los reportes leían `roja<N>`, y esa numeración ya no coincide con la de las ejecuciones FVerde. | Ahora leen `verde<N>` (en el área temporal de trabajo). |

## 5. Próximo paso

Modelo de inventario completo y verificado. Siguiente etapa, a definir por el autor. Lo pendiente fuera del modelo:
- adaptar formularios, vistas, plantillas, admin y comandos de inventario;
- decidir los helpers de pantalla (D-78);
- las correcciones de la documentación del TF anotadas en §8 del documento de pruebas.
