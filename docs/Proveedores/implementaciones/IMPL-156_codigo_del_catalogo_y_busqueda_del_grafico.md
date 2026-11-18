# IMPL-156: El código del catálogo, la búsqueda y el recuadro del gráfico

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores (lectura del catálogo, modelo y pestaña del gráfico) |
| **Tipo de cambio** | Corrección de problemas encontrados por el autor: pruebas nuevas y ajustadas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (15/11/2026): las respuestas 123 a 128 (el código del catálogo solo con letras y números, en la lectura y en el modelo; los items viejos los corrigió el autor recargando; la búsqueda como lista desplegable, con el criterio y 10 recomendaciones; el recuadro del gráfico con su texto inicial; la migración), las pruebas y la implementación |
| **Decisiones** | D-882 (en [PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)); D-883 y D-884 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)) |
| **Pruebas** | CP-1579 (nuevo), CP-1432 paso 10; CP-1554, CP-1556 a CP-1560 |
| **Documentación** | CU-27 paso 2; RF-08; CU-38; RF-11 |
| **Registros** | [Fase roja 18](../pruebas/Pruebas_FRoja_Proveedores_18.md), [fase verde 12](../pruebas/Pruebas_FVerde_Proveedores_12.md), [mutación 11](../pruebas/Pruebas_Mutacion_Proveedores_11.md) |

---

## 1. Los problemas

- **Los códigos con guiones:** la lectura del catálogo solo pasaba el código a mayúsculas y le sacaba los espacios de los extremos: un catálogo con EMP-00021 se guardaba así y nunca coincidía con el EMP00021 del inventario, así que el gráfico no encontraba ofertas.
- **La búsqueda:** las recomendaciones aparecían como botones sueltos, no como la lista desplegable del alta de descuentos por plazo.
- **El gráfico:** no estaba dentro de un recuadro, y antes de elegir un producto no se veía nada.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/catalogo.py` | Un código con algo que no sea una letra de la A a la Z o un número es un problema de la fila: &quot;Fila N: el código solo puede tener letras y números, sin espacios ni otros símbolos.&quot; (el catálogo se rechaza entero). |
| `apps/proveedores/models.py` | `ItemCatalogoPrecios.cod_producto` con el mismo control que el código del inventario (`validar_codigo`). |
| `apps/proveedores/migrations/0004_codigo_del_item_del_catalogo.py` (nuevo) | Registra la regla; no cambia la base. **Aplicada en la base de desarrollo** con permiso del autor, después del respaldo `respaldos/gamagestion_antes_codigo_catalogo_20261115.dump`. |
| `apps/proveedores/views/grafico.py` | Las recomendaciones reciben el texto buscado, para el mensaje. |
| `apps/proveedores/templates/proveedores/grafico.html`, `partials/_sugerencias.html` y `partials/_grafico.html` | El buscador con la lista desplegable (como en descuentos) y el criterio al lado; &quot;Nombre – CÓDIGO&quot;, &quot;Escriba el nombre o el código del producto.&quot; y &quot;No se encontraron productos que coincidan con la búsqueda.&quot;; la lista se cierra al elegir o al hacer clic fuera; el recuadro del gráfico, con &quot;Seleccione un producto para empezar a comparar precios&quot;. |
| `static/css/proveedores.css` | Sin los estilos viejos de las recomendaciones (la lista desplegable usa los de `modales.css`); el ancho del buscador y el margen del recuadro. |
| Pruebas | `test_catalogo.py` (CP-1579), `test_tablas.py` (CP-1432 paso 10), `test_vistas_grafico.py` (CP-1554, CP-1556 a CP-1560). |
| Documentos | Los dos documentos de pruebas, los registros, este IMPL y, fuera del proyecto, `Cambios_pendientes_documentacion3.md` (sección 1.7) y `Guia_de_despliegue.md`. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 18 (en el proyecto) | Fallan las 8 ejecuciones del cambio, por la regla que falta. |
| Fase verde 12: suite completa (en el proyecto) | **3185 pasan, 1 falla (CP-1443, esperado), 8 omitidas.** |
| Mutación 11 | 11 de 11 detectados. |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |

## 4. Pendiente

- El autor: probar en el navegador la lista desplegable (también que se cierre al hacer clic fuera) y el recuadro del gráfico, en modo claro y oscuro; volver a cargar un catálogo con códigos con guiones para ver el rechazo.
- Al desplegar: aplicar `proveedores.0004` en el servidor.
- Paso 7: la consulta de disponibilidad manual (CU-32).
