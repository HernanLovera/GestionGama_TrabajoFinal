# Pruebas: verificación por mutación, Inventario, ejecución 9

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 3, alta de producto. Las siete mutaciones que no se detectaban en la verificación 8 |
| **Pruebas** | `test_vistas_alta_producto.py` y `test_servicios.py`, con los casos nuevos de CP-184 y CP-192 |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 11) |
| **Fase roja** | [Pruebas_FRoja_Inventario_26.md](Pruebas_FRoja_Inventario_26.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_8.md](Pruebas_Mutacion_Inventario_8.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

Se repitieron, en una copia del proyecto con los casos nuevos (base de prueba `test_gamagestion_mutacion9`; línea base: 61 casos pasan), las siete mutaciones que la verificación 8 no detectaba: M12 y M44 a M49, del mismo catálogo. El resto del catálogo no cambia de resultado: los casos nuevos solo agregan detecciones.

**Comando por mutación** (en la copia): `pytest apps/inventario/tests/test_vistas_alta_producto.py apps/usuarios/tests/test_servicios.py --no-migrations --create-db`

## 2. Resultado por mutación

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M12 | "Cancelar" no controla el permiso | CP-184 | `test_sin_el_permiso_de_alta` | Detectada |
| M44 | el código del fraccionado puede ser igual al del paquete | CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios9-cod_fraccionable]` | Detectada |
| M45 | se acepta un código de fraccionado en un producto no fraccionable | CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios10-cod_fraccionable]` | Detectada |
| M46 | el contenido por unidades acepta decimales | CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios11-cant_paquete]` | Detectada |
| M47 | el formulario no controla el precio de venta máximo | CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios12-precio_compra]` | Detectada |
| M48 | la reposición acepta cero | CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios13-cant_reposicion]` | Detectada |
| M49 | el stock acepta negativos | CP-192 | `test_un_dato_invalido_se_informa_en_su_campo[cambios14-cant_stock]` | Detectada |

## 3. Conclusión

- **Se detectan las siete mutaciones**, cada una por el caso nuevo de su regla.
- Con la verificación 8, **las 51 mutaciones del paso 3 quedan detectadas**, y cada caso del paso 3 falla con una mutación de su propia regla.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion9/catalogo.py`, `mutacion9/ejecutar.py`, `mutacion9/res_MNN.xml` y `mutacion9/resultados.json`.
