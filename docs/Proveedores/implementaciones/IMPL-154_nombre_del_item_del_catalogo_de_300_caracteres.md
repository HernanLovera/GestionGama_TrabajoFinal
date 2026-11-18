# IMPL-154: El nombre del item del catálogo, de hasta 300 caracteres

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores (modelo y lectura del catálogo) |
| **Tipo de cambio** | Ajuste de pruebas existentes, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (15/11/2026): el límite de 300, hacerlo aparte del paso 12 y la migración (aplicada con respaldo) |
| **Decisiones** | D-869 (cambia D-846), en [PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md) |
| **Pruebas** | CP-1432, CP-1491 y CP-1494 |
| **Documentación** | Modelo relacional (`ItemCatalogoPrecios`); CU-27; RF-08 |
| **Registros** | [Fase roja 15](../pruebas/Pruebas_FRoja_Proveedores_15.md), [fase verde 10](../pruebas/Pruebas_FVerde_Proveedores_10.md), [mutación 9](../pruebas/Pruebas_Mutacion_Proveedores_9.md) |

---

## 1. Qué se resolvió

El nombre de un producto en el catálogo de un proveedor admite hasta 300 caracteres (antes, 100). Un catálogo con un problema se rechaza entero (D-828): con un límite bajo, un solo nombre largo dejaba sin actualizar todos los precios de ese proveedor. El nombre de un producto del inventario no cambia (100, y 89 al ingresarlo, por el fraccionado); el gráfico de precios (paso 12) avisa cuando el nombre de un catálogo supera los 89 y no se puede usar en el inventario.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/models.py` | `ItemCatalogoPrecios.nombre_producto`: `max_length` de 100 a 300. |
| `apps/proveedores/migrations/0003_nombre_del_item_de_300.py` (nuevo) | Amplía la columna. **Aplicada en la base de desarrollo** con permiso del autor, después del respaldo `respaldos/gamagestion_antes_nombre_300_20261115.dump`. |
| `apps/proveedores/catalogo.py` | La lectura rechaza un nombre de más de 300: &quot;Fila N: el nombre no puede superar los 300 caracteres.&quot;. |
| Pruebas | CP-1432 (301 se rechaza, 300 se acepta), CP-1491 (la fila 5 con 301) y CP-1494 paso 2 (se lee y se guarda un nombre de 300). |
| Documentos | `PRUEBAS_proveedores_modelos.md` (D-869, D-791, D-827, D-828, los casos y la fila del modelo relacional), los registros, este IMPL y, fuera del proyecto, `Cambios_pendientes_documentacion3.md` (sección 1.1) y `Guia_de_despliegue.md`. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 15 (en el proyecto) | Fallan CP-1432 pasos 8 y 9, CP-1491 y CP-1494 paso 2, por el límite de 100. |
| Fase verde 10: suite completa (en el proyecto) | **3145 pasan, 2 fallan (CP-1443 y CP-1444, esperado), 8 omitidas.** |
| Mutación 9 | 6 de 6 detectados. |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |

## 4. Pendiente

- Al desplegar: aplicar `proveedores.0003` en el servidor (con las demás migraciones de proveedores).
- Paso 12 del plan (adelantado por el autor): el gráfico de precios y aplicar el precio de compra (CU-38 a CU-40).
