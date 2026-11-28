# IMPL-222: Mi cuenta sin la pestaña &quot;Configuración&quot;

| | |
|---|---|
| **Fecha** | 27/11/2026 |
| **Módulo** | Usuarios (Mi cuenta) |
| **Tipo de cambio** | Pedido del autor, con TDD: decisión, caso de prueba, prueba, fase roja e implementación (fase verde), sin mutación |
| **Aprobado por** | Autor del proyecto (27/11/2026): las respuestas 1256 a 1259 (mantener la columna de pestañas; CP-1303 prueba que la pestaña &quot;Mi cuenta&quot; funcione; el flujo de siempre; el clic se controla leyendo el HTML); D-1300 y CP-1303; la prueba y su nombre (`test_la_pestana`); la implementación |
| **Decisiones** | D-1300 ([PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)), que modifica D-698 |
| **Pruebas** | CP-1303 (`apps/usuarios/tests/test_mi_cuenta.py`) |

---

## 1. Qué se resolvió

- **Se quitó la pestaña &quot;Configuración&quot;** de la ventana Mi cuenta, con su panel vacío.
- **La columna de pestañas se mantiene** con la pestaña &quot;Mi cuenta&quot; sola, abierta al empezar, para que en el futuro agregar una pestaña sea solo sumar su botón y su panel. Por eso siguen la función `mostrarPestanaMiCuenta(boton)` y las reglas de las pestañas en `static/css/modales.css`.
- **CP-1303** verifica ahora el funcionamiento de la pestaña: una sola, &quot;Mi cuenta&quot;, marcada como abierta y conectada con su panel, que está a la vista con los datos; y que la función marca la pestaña tocada y muestra solo su panel, sin ir al servidor.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/usuarios/templates/usuarios/partials/_modal_mi_cuenta.html` | Sin el botón &quot;Configuración&quot; ni su panel; el comentario de la cabecera, actualizado. |
| Pruebas | `apps/usuarios/tests/test_mi_cuenta.py`: `test_las_pestanas` pasa a `test_la_pestana` (CP-1303). |
| Documentos | En [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md): D-1300, el caso CP-1303 y la fila D-1300 → CP-1303. La documentación del TF no cambia: no menciona las pestañas. |

## 3. Registros

- [Pruebas_FRoja_Usuarios_16.md](../pruebas/Pruebas_FRoja_Usuarios_16.md): falla CP-1303 (la ventana todavía tenía &quot;Configuración&quot;); las otras 12 de Mi cuenta pasan.
- [Pruebas_FVerde_Usuarios_22.md](../pruebas/Pruebas_FVerde_Usuarios_22.md): suite completa, 4207 pasan, ninguna falla y ninguna omitida.

## 4. Para tener en cuenta

- **Sin mutación:** el cambio solo quita código, sin lógica nueva (respuesta 1258).
- **Verificación manual:** a cargo del autor, recargando con Ctrl+F5: Mi cuenta muestra solo la pestaña &quot;Mi cuenta&quot;, con los datos.
