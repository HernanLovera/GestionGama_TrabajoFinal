# Pruebas — Fase roja 33 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: corrección de las pautas (lo enviado se controla con formularios) y la consulta del cobro sin la pantalla de carga |
| **Pruebas** | `apps/ventas/tests/test_vistas_pautas.py` (CP-938 a CP-947) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-482 a D-493, sección 13) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_32.md](Pruebas_FRoja_Ventas_32.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (08/11/2026). |

---

## 1. Ejecución

En el proyecto: **16 ejecuciones, 11 fallan y 5 pasan.**

## 2. Por qué fallan

| Prueba | Ejecuciones | Por qué |
|---|---|---|
| CP-938, el estado, el método de pago y la búsqueda con un carácter nulo | 3 | **Error del servidor:** la base rechaza el carácter nulo en la consulta ("A string literal cannot contain NUL"). |
| CP-938, el cajero y la fecha con un carácter nulo | 2 | No se muestra ninguna venta, en lugar de tomar el valor por defecto (todas). |
| CP-939 | 1 | Los enlaces de las páginas llevan el parámetro desconocido "x". |
| CP-940 | 1 | Ídem en la pestaña de reservas. |
| CP-942 | 1 | El comentario vuelve con los espacios de los extremos, y un método desconocido ("Bitcoin") se devuelve tal cual. |
| CP-943 | 1 | La ventana de cancelar reenvía "Bitcoin" como método de pago. |
| CP-946 | 1 | **Error del servidor:** un aviso con la orden como número (123) no se rechaza como mal formado. Para la pasarela, un error del servidor significa que debe reintentar. |
| CP-947 | 1 | El elemento que consulta el estado cada 3 segundos no lleva `data-sin-carga`: la pantalla de carga aparece en cada consulta. |

## 3. Las que ya pasan

Son controles de regresión: lo que hoy ya se comporta como piden las decisiones, y que la corrección debe conservar.

| Prueba | Ejecuciones |
|---|---|
| CP-938, la pestaña desconocida | 2 |
| CP-941 (quitar un código ajeno o con un carácter nulo) | 1 |
| CP-944 (una clave de orden que no se puede leer) | 1 |
| CP-945 (un resultado desconocido en la simulación) | 1 |

Black reacomodó algunas líneas de las pruebas nuevas.
