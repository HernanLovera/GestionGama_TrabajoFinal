# IMPL-153: Ver y descargar el catálogo de un proveedor (paso 6)

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores (pantalla); usuarios (dos pruebas omitidas) |
| **Tipo de cambio** | Pruebas nuevas, fases rojas (en el proyecto y en una copia), implementación (fase verde), verificación por mutación y pruebas ajustadas por la mutación |
| **Aprobado por** | Autor del proyecto (14/11/2026): las decisiones D-860 a D-868, las pruebas, la implementación y los ajustes de la mutación; además, omitir CP-1148 y CP-1149 hasta el módulo de pedidos |
| **Decisiones** | D-860 a D-868 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)) |
| **Pruebas** | CP-1537 a CP-1547 |
| **Documentación** | CU-36; CO-42 y su DSD; RF-10; RNF-12 |
| **Registros** | [Fase roja 13](../pruebas/Pruebas_FRoja_Proveedores_13.md), [fase roja 14](../pruebas/Pruebas_FRoja_Proveedores_14.md), [fase verde 9](../pruebas/Pruebas_FVerde_Proveedores_9.md), [mutación 8](../pruebas/Pruebas_Mutacion_Proveedores_8.md) |

---

## 1. Qué se resolvió

- **La ventana del catálogo** (CU-36): el botón &quot;Ver catálogo&quot; de cada fila abre una ventana con el nombre del proveedor, el archivo más reciente con su fecha y hora, la cantidad de productos y la lista completa (código, nombre y precio de compra), por código, con barra de desplazamiento; &quot;Descargar&quot; y &quot;Cerrar&quot;. Sin catálogo, avisa que el proveedor todavía no tiene uno. También se ve el de un proveedor dado de baja.
- **La descarga** (RF-10): el archivo más reciente, con su nombre original; el permiso se controla antes de entregarlo, porque los archivos no son públicos.
- **El acceso:** el permiso de ver los proveedores (Gerente y Empleado); un proveedor que no existe se informa (DSD de CO-42). Ver y descargar no se anuncian.
- **Pedido del autor en este paso:** CP-1148 y CP-1149 (el botón Pedidos del menú) se marcan para omitirse hasta el módulo de pedidos, como las de inventario.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/views/proveedores.py` | Las vistas `ver_catalogo` y `descargar_catalogo`. |
| `apps/proveedores/urls.py` | `proveedores:ver_catalogo` (/proveedores/&lt;id&gt;/catalogo/) y `proveedores:descargar_catalogo` (/proveedores/&lt;id&gt;/catalogo/descargar/). |
| `apps/proveedores/templates/proveedores/partials/_modal_catalogo.html` (nuevo) | La ventana del catálogo. |
| `apps/proveedores/templates/proveedores/partials/_tabla_proveedores.html` | El botón &quot;Ver catálogo&quot;, conectado (sin cambiar la dirección), y su comentario. |
| `static/css/proveedores.css` | El ancho de la ventana y la barra de desplazamiento de la lista. |
| Pruebas | `apps/proveedores/tests/test_vistas_ver_catalogo.py` (nuevo); en `apps/usuarios/tests/test_sesion.py`, CP-1148 y CP-1149 marcadas para omitirse. |
| Documentos | `PRUEBAS_proveedores_pantallas.md` (D-860 a D-868, CP-1537 a CP-1547), `PRUEBAS_usuarios_pantallas.md` (CP-1148 y CP-1149: Pendiente), los registros y este IMPL. |

## 3. Problemas y errores

- **Dos pruebas mal escritas, corregidas antes de aplicarlas:** una contaba el anuncio de la carga de catálogo que hace la propia prueba; otra esperaba una redirección común donde HTMX recibe su propia indicación de ir al inicio de sesión.
- **La mutación** dejó 3 sobrevivientes (el orden de la lista, el archivo de otro proveedor y el nombre de la descarga); el autor aprobó los ajustes de D-868, que los detectan.

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 13 (en el proyecto) | 13 de 13 fallan: no existen las direcciones. |
| Fase roja 14 (en una copia, con las piezas vacías) | 13 de 13 fallan por su regla. |
| Fase verde 9: suite completa (en el proyecto) | **3144 pasan, 2 fallan (CP-1443 y CP-1444, esperado), 8 omitidas.** |
| Fase verde 9: proveedores, con los ajustes de D-868 | 333 pasan, 2 fallan (esperado). |
| Mutación 8 | 23 de 23 detectados (3 con los ajustes de D-868). Los 11 casos con un mutante propio. |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Pautas de seguridad | El permiso y la sesión se controlan en el servidor en las dos vistas; el proveedor se busca por su id; la descarga entrega solo el archivo de ese proveedor (CP-1544) y nunca una ruta armada con datos del usuario. |

## 5. Pendiente

- El autor: probar la ventana y la descarga en el navegador (en modo claro y oscuro).
- Paso 7: la consulta de disponibilidad manual (CU-32).
