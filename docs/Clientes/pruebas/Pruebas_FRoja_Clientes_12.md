# Pruebas — Fase roja 12 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes: la reserva del cliente desde el enlace (paso 5), el hueco de la mutación 9 |
| **Pruebas** | `apps/clientes/tests/test_alta_reserva.py`: la prueba de CP-937 |
| **Documento de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) (CP-937; D-481 ampliada) |
| **Ejecución anterior** | [Pruebas_Mutacion_Clientes_9.md](Pruebas_Mutacion_Clientes_9.md) |
| **Cambios en el proyecto** | El caso y su prueba, aprobados por el autor (08/11/2026). |

---

## 1. Qué se agregó

**CP-937:** mientras otra operación tiene bloqueado TOR001 y deja su stock en 1 (como una venta en curso), el cliente reserva 2 unidades. La reserva tiene que esperar y rechazarse con "No hay unidades suficientes: hay 1.". D-481 suma esa regla: una reserva y otra operación sobre sus productos se hacen de a una.

## 2. Ejecución

En una copia, con el mutante que había sobrevivido:

| Mutante | Resultado de CP-937 |
|---|---|
| Ninguno (la implementación) | Pasa. |
| M14 no bloquea los productos | Falla: la reserva no espera, lee el stock anterior (30) y se registra. |

Black acepta la prueba.
