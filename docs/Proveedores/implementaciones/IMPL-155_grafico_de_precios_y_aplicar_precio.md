# IMPL-155: El gráfico de precios y aplicar el precio de compra (paso 12)

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores (pestaña del gráfico); inventario (aplicar el precio de compra); roles (la descripción de un permiso) |
| **Tipo de cambio** | Pruebas nuevas y ajustadas, fases rojas (en el proyecto y en una copia), implementación con migración (fase verde), verificación por mutación y pruebas agregadas por la mutación |
| **Aprobado por** | Autor del proyecto (15/11/2026): adelantar el paso 12 del plan; las decisiones D-870 a D-881 (la pantalla y su acceso, la búsqueda, el gráfico de la imagen del autor, los casos especiales, la confirmación con la casilla del nombre y sus avisos, qué viaja en la confirmación, el permiso para aplicar, el método de inventario y dónde van las pruebas); las pruebas; la implementación (con las funciones auxiliares, `CRITERIOS` y sin `NOMBRE_MAXIMO`); la migración (aplicada con respaldo) y los pasos de la mutación |
| **Decisiones** | D-870 a D-878, D-880 y D-881 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)); D-879 (en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)) |
| **Pruebas** | CP-1554 a CP-1578 y CP-1444 (proveedores); CP-1548 a CP-1552 (inventario); CP-1553 y CP-1032 (roles) |
| **Documentación** | CU-38, CU-39, CU-40; CO-44 a CO-46 y sus DSS y DSD; RF-11; RF-20 |
| **Registros** | [Fase roja 16](../pruebas/Pruebas_FRoja_Proveedores_16.md), [fase roja 17](../pruebas/Pruebas_FRoja_Proveedores_17.md), [fase verde 11](../pruebas/Pruebas_FVerde_Proveedores_11.md), [mutación 10](../pruebas/Pruebas_Mutacion_Proveedores_10.md) |

---

## 1. Qué se resolvió

- **La pestaña &quot;Gráfico precios&quot;** (CU-38): una pantalla propia, con las pestañas del módulo; se busca un producto empaquetado activo por nombre o por código, con hasta 10 recomendaciones a medida que se escribe.
- **El gráfico** (CU-39), como en la imagen del autor: el producto, la mejor y la peor oferta (o la única) y una fila por proveedor activo que lo tiene en su catálogo (por su código), con el nombre en su catálogo, la barra (el precio más alto es el 100 %), el precio y el botón &quot;Aplicar precio&quot;. Sin ofertas, se informa; las de precio 0 no se muestran.
- **Aplicar el precio** (CU-40): la confirmación muestra los precios de compra actual y nuevo y los precios de venta nuevos (del paquete y del fraccionado), y la casilla &quot;Modificar también el nombre del producto&quot; (o el aviso de por qué no se puede: igual, vacío o más de 89 caracteres). Al aceptar, se aplica el precio del catálogo (y el nombre, con el del fraccionado &quot;… - a granel&quot;), se anuncia y se vuelve al gráfico del mismo producto.
- **Seguridad:** viajan solo la oferta, el producto y el precio mostrado (para comparar); el precio y el nombre se leen del catálogo, y si la oferta cambió no se aplica nada. Ver los proveedores y modificar productos se controlan en el servidor.
- **La descripción del permiso de ver los proveedores** incluye la pestaña del gráfico.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `ProductoEmpaquetado.aplicar_precio_compra(precio_compra, nombre=None)`. |
| `apps/roles/migrations/0007_descripcion_de_ver_proveedores.py` (nuevo) | Cambia la descripción; deshacerla vuelve a la anterior. **Aplicada en la base de desarrollo** con permiso del autor, después del respaldo `respaldos/gamagestion_antes_grafico_20261115.dump`. |
| `apps/proveedores/forms.py` | `BusquedaGraficoForm`, `ProductoGraficoForm` y `AplicarPrecioForm`; `oferta_vigente` y `aviso_del_nombre`; `CRITERIOS`, `OFERTA_CAMBIADA` y `PRODUCTO_INEXISTENTE`. |
| `apps/proveedores/views/grafico.py` (nuevo) y `views/__init__.py` | Las vistas `grafico`, `sugerencias_grafico`, `confirmar_precio` y `aplicar_precio`, con `aviso`, `pesos`, `ofertas_del_producto`, `contexto_del_grafico` y `sin_acceso_a_aplicar`. |
| `apps/proveedores/urls.py` | Las cuatro direcciones, bajo grafico/. |
| `apps/proveedores/templates/proveedores/grafico.html` y `partials/_pestanas.html`, `_grafico.html`, `_sugerencias.html`, `_modal_aplicar_precio.html` (nuevos); `proveedores.html` | La pantalla, las pestañas compartidas (que también usa la de proveedores), el gráfico, las recomendaciones y la confirmación. |
| `static/css/proveedores.css` | Los estilos del gráfico. |
| Pruebas | `apps/proveedores/tests/test_vistas_grafico.py` (nuevo); en `apps/inventario/tests/test_models.py`, la sección del método; en `apps/roles/tests/test_models.py`, CP-1553 y la descripción nueva en CP-1032. |
| Documentos | `PRUEBAS_proveedores_pantallas.md`, `PRUEBAS_inventario_modelos.md`, `PRUEBAS_roles_modelos.md`, los registros, este IMPL y, fuera del proyecto, `Cambios_pendientes_documentacion3.md` (sección 1.7) y `Guia_de_despliegue.md`. |

## 3. Problemas y errores

- **El largo del nombre:** un empaquetado se ingresa con hasta 89 caracteres (por el fraccionado), y el catálogo admite 300 (D-869): el autor eligió un aviso en lugar de la casilla.
- **Dos pruebas mal escritas, corregidas antes de aplicarlas:** una dependía del orden de los atributos de las pestañas; otra (CP-1575 paso 4) usaba una oferta inventada en lugar de la que desaparece del catálogo.
- **La mutación** dejó 2 sobrevivientes; el autor aprobó los pasos de D-881, que los detectan.

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 16 (en el proyecto) | Fallan las 36 ejecuciones del paso: no existen las direcciones, el método ni la migración. |
| Fase roja 17 (en una copia, con las piezas vacías) | 35 de 36 fallan por su regla; CP-1562 (lo que no entra) pasa porque la pieza vacía no muestra nada. |
| Fase verde 11: suite completa (en el proyecto) | **3181 pasan, 1 falla (CP-1443, esperado), 8 omitidas.** CP-1444 pasa. |
| Fase verde 11: proveedores, inventario y roles, con los pasos de D-881 | 824 pasan, 1 falla (CP-1443). |
| Mutación 10 | 50 de 50 detectados (2 con los pasos de D-881). Los 31 casos del paso con un mutante propio. |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |

## 5. Pendiente

- El autor: probar el gráfico en el navegador (la búsqueda, el gráfico en modo claro y oscuro, la confirmación con y sin la casilla, y aplicar).
- Al desplegar: aplicar `roles.0007` en el servidor.
- Paso 7: la consulta de disponibilidad manual (CU-32).
