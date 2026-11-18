# Pruebas — Fase roja 26 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 04/11/2026 |
| **Módulo** | Gestión de ventas: anular una venta desde la pantalla (paso 9), huecos de la mutación 18 |
| **Pruebas** | `apps/ventas/tests/test_vistas_anular.py`: CP-761 (ajustado) y CP-771 (paso 4 nuevo) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (sección 9) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_18.md](Pruebas_Mutacion_Ventas_18.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la mutación 18 sobrevivieron dos mutantes que muestran huecos. El autor aprobó cubrirlos:
- **V12 ("Volver" muestra lo enviado y no lo validado):** CP-771 suma el paso 4. "Volver" con las notas con espacios en los extremos tiene que mostrarlas sin los espacios, porque D-396 dice que vuelve con lo validado.
- **T04 (el detalle desplegado no ocupa la columna nueva):** CP-761 verifica que el detalle de cada venta ocupe todas las columnas de la tabla. Son 7 con el permiso de anular y 6 sin él.

El tercer sobreviviente, A03, es equivalente y no necesita prueba.

## 2. Ejecución

La implementación ya está aplicada, así que la fase roja se comprueba con los mutantes.

| Corrida | Ejecuciones | Resultado | Por qué |
|---|---|---|---|
| En el proyecto, CP-761 y CP-771 (paso 4) | 2 | 2 pasan | La implementación ya cumple los dos casos. |
| En la copia con el mutante V12 | 1 | **Falla** CP-771 (paso 4) | La ventana muestra las notas con los espacios. |
| En la copia con el mutante T04 | 1 | **Falla** CP-761 | El detalle ocupa 6 columnas y la tabla tiene 7. |

Se revisó el motivo de cada falla: viene del mutante. Ninguna prueba falla por un error propio.
