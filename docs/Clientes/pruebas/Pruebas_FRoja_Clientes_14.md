# Pruebas — Fase roja 14 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de clientes: solo vale el último enlace de cada promoción (corrección D-582) |
| **Pruebas** | CP-1136 a CP-1139 (`apps/clientes/tests/test_alta_reserva.py`, sección 12) y CP-1140 (`apps/clientes/tests/test_reserva_cliente.py`, sección 16) |
| **Documento de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) y [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (D-582) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (10/11/2026). |
| **Comando** | `pytest` de esas dos clases, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 5 |
| Pasan | 0 |

## 2. Por qué fallan

| Caso | Por qué |
|---|---|
| CP-1136 | El enlace anterior se sigue abriendo después de registrarse uno nuevo de la misma promoción. |
| CP-1137 | El enlace anterior vencido informa que expiró, y no que fue reemplazado. |
| CP-1138 | Con el enlace anterior se puede reservar. |
| CP-1139 | Después de desactivar y reactivar el descuento, el enlace del primer correo se sigue abriendo. |
| CP-1140 | La página del enlace anterior sigue mostrando la tabla y permite seguir con la reserva. |

Todas fallan por lo que falta implementar.

**Corrección de una prueba durante la implementación.** En CP-1140, el botón "Cancelar" se pedía como un envío de formulario; en la página es un enlace (se pide con GET, como en CP-928). Se corrigió la forma de pedirlo; lo que el caso espera no cambió.
