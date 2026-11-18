# IMPL-163: la reserva pasiva, paso 3 — fraccionar con paquetes reservados

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de inventario y ventas |
| **Tipo de cambio** | Paso 3 del plan de la reserva pasiva (D-928): decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17/11/2026): las reglas (respuestas 324 a 327 y 329), los casos (328), las pruebas (330), la implementación (331), el paso agregado por la mutación (332) y quitar el mínimo 0 (333) |
| **Decisiones** | D-941 (en [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md)), D-942 (en [PRUEBAS_inventario_pantallas.md](../../Inventario/pruebas/PRUEBAS_inventario_pantallas.md)) |
| **Pruebas** | CP-1681 a CP-1685, nuevos; CP-952 (paso 3), con nuevo resultado esperado |
| **Documentación** | CU-25 (paso 2, paso 5 y excepción 5a) |

---

## 1. Qué se resolvió

- **Fraccionar usa lo disponible.** `fraccionar` cancela antes las reservas vencidas y solo fracciona los paquetes en stock que no aparta ninguna reserva pendiente. Si la cantidad los supera, el error es el de siempre y no cambia nada.
- **La ventana muestra lo disponible.** El recuadro dice "posee 10 paquetes disponibles para fraccionar (2 en reserva)."; el error de la cantidad, "(Hay 10 paquetes disponibles y 2 en reserva)."; sin reservas, como antes. El formulario calcula los disponibles y los reservados al crearse; la plantilla los toma de él.
- **Todo reservado:** la ventana no se abre y avisa "No hay paquetes disponibles para fraccionar (12 en reserva).".
- **CP-952:** la última bolsa de CEM001, reservada, ya no se puede fraccionar; la reserva sigue pendiente.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `fraccionar` cancela las vencidas; `descontar_stock` controla contra el stock menos lo reservado. |
| `apps/inventario/forms.py` | `FraccionarForm`: `disponibles` y `en_reserva`, y el error con lo reservado. |
| `apps/inventario/views/productos.py` | `validar_operacion_fraccionar`: el aviso con todos los paquetes reservados. |
| `apps/inventario/templates/inventario/partials/_modal_fraccionar.html` | El recuadro con lo disponible y lo reservado. |
| `apps/ventas/tests/test_reserva_pasiva.py` | CP-1681 a CP-1685. |
| `apps/ventas/tests/test_cancelacion_automatica.py` | El nuevo resultado esperado de CP-952 (paso 3). |
| Documentos de pruebas de inventario y ventas | D-941, D-942, las secciones 30 (modelos) y 28 (pantallas), CP-952 y las tablas. |

Sin migraciones.

## 3. Registros

- [Pruebas_FRoja_Ventas_42.md](../pruebas/Pruebas_FRoja_Ventas_42.md): 7 pruebas fallan; CP-1681 paso 1 pasa (ya era así).
- [Pruebas_FVerde_Ventas_36.md](../pruebas/Pruebas_FVerde_Ventas_36.md): la suite completa, 3323 pasan, ninguna falla.
- [Pruebas_Mutacion_Ventas_37.md](../pruebas/Pruebas_Mutacion_Ventas_37.md): 11 mutantes; 9 detectados, F11 detectado con el paso agregado y F04 quitado del código.

## 4. Pendiente

- **La caja blanca** de los pasos 1 a 3 quedó para más adelante, por decisión del autor.
- Sigue el paso 4: el enlace de la promoción.
