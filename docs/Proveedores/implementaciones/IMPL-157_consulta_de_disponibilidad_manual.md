# IMPL-157: La consulta de disponibilidad manual

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Módulo** | Gestión de proveedores (paso 7: la consulta de disponibilidad manual); roles (el permiso nuevo); inventario (la consulta pendiente real) |
| **Tipo de cambio** | Paso del plan: pruebas y documentación, fase roja, implementación con migraciones (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (15/11/2026): las respuestas 131 a 188 (las ventanas de sus imágenes, la confirmación, el registro en una transacción corta con bloqueo, los correos en segundo plano con el aviso al gerente, el estado Errónea, la cantidad máxima de 100.000, el permiso nuevo, la pantalla de consultas de su imagen con el total, los nombres), las pruebas, la implementación (con `Consulta.consultar`, el nombre que pidió) y las migraciones |
| **Decisiones** | D-885 a D-900 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md); D-897, en [PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)) |
| **Pruebas** | CP-1580 a CP-1622; CP-1418, CP-1428, CP-1443, CP-1445; en otros módulos, CP-107 (inventario), CP-1032, CP-1033, CP-1061, CP-1067 (roles) y CP-1126 (usuarios) |
| **Documentación** | CU-32; CO-37 a CO-41 y sus DSD; RF-07; RF-20; DEP-02 |
| **Registros** | [Fase roja 19](../pruebas/Pruebas_FRoja_Proveedores_19.md), [fase verde 13](../pruebas/Pruebas_FVerde_Proveedores_13.md), [mutación 12](../pruebas/Pruebas_Mutacion_Proveedores_12.md) |

---

## 1. Qué hace

- **La pestaña &quot;Consultas de disponibilidad&quot;** (`proveedores/consultas/`): todas las consultas, de la más nueva a la más vieja, 15 por página, con el total, la búsqueda por código y el filtro por estado. Los botones &quot;Ver proveedores&quot; y &quot;Ver&quot; se ven, pero son del paso 11.
- **La consulta nueva**, desde el botón &quot;Consulta de disponibilidad&quot; de la pestaña de proveedores (solo con el permiso `proveedores.realizar_consulta`): la ventana de los proveedores, la de los productos (buscador, lista con cantidades y mensaje), la confirmación y el registro.
- **El registro** (`Consulta.consultar`): una transacción corta, con los proveedores y los productos bloqueados y releídos; crea la consulta, una respuesta por proveedor y sus items, y al terminar pide la tarea de los correos.
- **Los correos** (`enviar_correos_de_consulta`, en segundo plano): uno por proveedor, por una sola conexión, con el código del enlace generado en la tarea (la base guarda solo su huella). Los que fallan se avisan al gerente (`avisar_correos_no_enviados`, notificación y correo); si no sale ninguno, la consulta pasa a Errónea.
- **Inventario**: `producto_en_consulta_pendiente` responde con las consultas pendientes reales; no se puede dar de baja un producto que está en una.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/models.py` | El estado &quot;Errónea&quot; de la consulta; la cantidad del item hasta 100.000 (modelo y base); `Consulta.consultar`. |
| `apps/proveedores/migrations/0005_consulta_erronea_y_cantidad_maxima.py` (nuevo) | El estado y la regla de la cantidad en la base. |
| `apps/roles/migrations/0008_permiso_de_realizar_consultas.py` (nuevo) | El permiso nuevo, para el Gerente. |
| `apps/proveedores/forms.py` | `FiltroConsultasForm`, `ProveedoresConsultaForm`, `ConsultaForm`, `AgregarProductoConsultaForm` y `BusquedaProductoConsultaForm`. |
| `apps/proveedores/views/consultas.py` (nuevo) y `views/__init__.py` | La pantalla y las siete vistas de la consulta nueva. |
| `apps/proveedores/urls.py` | Las ocho direcciones. |
| `apps/proveedores/tasks.py` | La tarea de los correos y el aviso al gerente. |
| `apps/proveedores/servicios.py` | `producto_en_consulta_pendiente` real. |
| Plantillas | `consultas.html` y, en `partials/`, `_tabla_consultas.html`, `_modal_proveedores_consulta.html`, `_modal_productos_consulta.html`, `_lista_productos_consulta.html`, `_sugerencias_consulta.html`, `_modal_confirmar_consulta.html`; la pestaña en `_pestanas.html`; el botón con el permiso en `proveedores.html`. |
| `static/css/proveedores.css` | Los estilos de la pantalla y de las ventanas. |
| Pruebas | `test_vistas_consultas.py` y `test_vistas_consulta_manual.py` (nuevos); `test_tablas.py`, `test_vistas_proveedores.py`; inventario `test_models.py` (CP-107 sin omitir); roles `test_models.py` y `test_admin.py`; usuarios `test_servicios.py`. |
| Documentos | Los documentos de pruebas de proveedores, inventario (y sus dependencias externas), roles y usuarios; los registros; este IMPL; fuera del proyecto, `Cambios_pendientes_documentacion3.md` (sección 1.7) y `Guia_de_despliegue.md`. |

Las migraciones se aplicaron en la base de desarrollo con permiso del autor, después del respaldo `respaldos/gamagestion_antes_consulta_manual_20261115.dump`.

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 19 (en el proyecto) | 94 fallan y 28 con error al prepararse, por lo que faltaba; 11 pasan (las que no dependían de nada nuevo). |
| Fase verde 13: suite completa (en el proyecto) | **3305 pasan, 0 fallan, 7 omitidas.** |
| Mutación 12 | **45 de 45 detectados**, después de agregar CP-1622 (D-900, aprobada por el autor) para el producto repetido en lo enviado. |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |

Dos pruebas aprobadas se corrigieron en su preparación, sin cambiar lo esperado: CP-1619 desactiva al gerente con `baja` y el estado Inactivo (`is_active` no es un dato), y CP-1608 paso 2 pide la pantalla a la misma hora congelada (con la hora real, la sesión había vencido).

## 4. Pendiente

- El autor: probar en el navegador las ventanas (las casillas y los seleccionados, el buscador, quitar un producto, el contador del mensaje) y la pantalla de consultas, en modo claro y oscuro; con el `.env` local, ver llegar un correo de consulta.
- Al desplegar: aplicar `proveedores.0005` y `roles.0008` en el servidor; el worker de Celery manda los correos.
- Paso 8: la página de respuesta del proveedor (el enlace del correo todavía no abre nada).
