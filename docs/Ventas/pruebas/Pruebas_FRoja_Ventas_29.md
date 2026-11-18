# Pruebas — Fase roja 29 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: la pestaña de reservas (paso 9b), huecos de la mutación 20 |
| **Pruebas** | `apps/ventas/tests/test_vistas_reservas.py`: CP-661 y CP-790 (ajustados) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (secciones 10 y 11) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_20.md](Pruebas_Mutacion_Ventas_20.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la mutación 20 sobrevivieron cinco mutantes. El autor aprobó cubrir tres:
- **H01 (el título sigue siendo "Ventas"):** CP-661 ya decía que el título es "Reservas". La prueba ahora lo controla.
- **H07 (los filtros no envían la pestaña):** CP-661 suma que el formulario de los filtros pide la lista de la pestaña de reservas. La prueba controla que ese formulario tenga el campo oculto `pestana` con el valor `reservas`.
- **U01 (la ventana con otra dirección):** CP-790 suma que la ventana se pide por la dirección `/ventas/reservas/<clave>/productos/` (D-404).

Los otros dos, G03 y F08, son equivalentes. El autor decidió dejar la restricción redundante de G03, igual que en la venta.

## 2. Ejecución

La implementación ya está aplicada, así que la fase roja se comprueba con los mutantes.

| Corrida | Ejecuciones | Resultado | Por qué |
|---|---|---|---|
| En el proyecto, CP-661 y CP-790 | 2 | 2 pasan | La implementación ya cumple los dos casos. |
| En la copia con el mutante H01 | 1 | **Falla** CP-661 | El título es "Ventas". |
| En la copia con el mutante H07 | 1 | **Falla** CP-661 | El formulario de los filtros no tiene el campo oculto de la pestaña. |
| En la copia con el mutante U01 | 30 | **Falla** CP-790 | La dirección de la ventana es otra. |

Se revisó el motivo de cada falla: viene del mutante. Ninguna prueba falla por un error propio.

**Corrección de la prueba durante esta fase.** En la primera corrida, CP-661 fallaba también sin el mutante: la prueba tomaba el primer formulario de la página, que es el de cerrar sesión del menú lateral. Se corrigió para que busque el formulario que tiene los filtros (y controle que sea uno solo). Corrida de nuevo, pasa en el proyecto y falla con cada mutante.
