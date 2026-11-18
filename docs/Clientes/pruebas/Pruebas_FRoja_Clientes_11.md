# Pruebas — Fase roja 11 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes: la reserva del cliente desde el enlace (paso 5), CP-936 |
| **Pruebas** | `apps/clientes/tests/test_reserva_cliente.py`: la prueba de CP-936 (algo cambia justo antes de registrar) |
| **Documento de pruebas** | [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (CP-936) |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_10.md](Pruebas_FRoja_Clientes_10.md) |
| **Cambios en el proyecto** | Solo el caso y su prueba, aprobados por el autor (08/11/2026). |

---

## 1. Por qué se agrega

Al revisar la cobertura en la copia, quedó sin recorrer la parte de la pantalla que atiende un cambio ocurrido entre la validación de Aceptar y el registro de la reserva: otro cliente se lleva el stock, cambia un precio o el cliente es dado de baja. El modelo ya lo rechaza (CP-935). El caso comprueba que la página muestre la tabla actual con el error, o el mensaje del enlace, en lugar de un error del servidor. La prueba hace el cambio en la base justo antes del registro.

## 2. Ejecución

La implementación ya estaba aplicada cuando se agregó el caso, así que la fase roja se hizo en una copia, con un mutante: la vista deja pasar el rechazo del alta sin atenderlo.

| Mutante | Resultado de CP-936 |
|---|---|
| Ninguno (la implementación) | Pasa. |
| El rechazo del alta llega sin atender | Falla: el rechazo ({'cantidad_TOR002': ['No hay unidades suficientes: hay 2.']}) llega como un error del servidor. |

Black acepta la prueba.
