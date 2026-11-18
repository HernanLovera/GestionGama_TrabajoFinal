# Pruebas — Fase roja 28 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: la pestaña de reservas (paso 9b) |
| **Pruebas** | Las mismas de [Pruebas_FRoja_Ventas_27.md](Pruebas_FRoja_Ventas_27.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_27.md](Pruebas_FRoja_Ventas_27.md) |
| **Cambios en el proyecto** | Ninguno: se corrió en una copia. Después de esta corrida se corrigió en el proyecto la prueba de CP-791 (ver la sección 3). |

---

## 1. El esqueleto de la copia

Como en el paso 1, la copia tiene solo lo necesario para que las pruebas puedan correr, sin las reglas:
- **`Reserva`** tiene `subtotal` y `descuento_total`, como números de dos decimales, sin el control de no negativos ni el del total (con una migración solo de la copia).
- **La dirección `ventas:productos_reserva`** existe, pero su vista no está implementada (`NotImplementedError`).
- **La pestaña "Reservas"** sigue mostrando el aviso de que no está disponible.

## 2. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 36 |
| Pasan | 595 |
| Omitidas | 4 |

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| Pestaña de reservas (CP-661, CP-778 a CP-786) | 25 | La pestaña muestra el aviso: no hay lista (`KeyError: 'reservas'`), ni contador, ni filtros. |
| Acceso (CP-791) | 1 | La vista de los productos no está implementada. |
| Ver productos de una reserva (CP-787 a CP-790) | 4 | `NotImplementedError`. |
| Subtotal y descuento negativos en la validación (CP-777 pasos 3 y 4) | 2 | Sin el control de no negativos, no se informa el error en ese dato. |
| Descuento negativo en la base (CP-777 paso 5) | 1 | La base acepta el descuento -0,01. |
| Total distinto del subtotal menos el descuento (CP-777 pasos 6 a 9) | 3 | No se informa el error y la base guarda la reserva. |

Se revisó el motivo de cada falla: viene de lo que falta implementar. Ninguna prueba falla por un error propio, salvo la de la sección 3.

**Lo que pasa en el esqueleto, y por qué está bien:**
- **El subtotal y el descuento obligatorios (CP-777 pasos 1 y 2)** y los totales válidos (pasos 10 y 11): el número de dos decimales ya es obligatorio y los acepta.
- **CP-575 y CP-576:** solo cambiaron los datos de la reserva.
- **El subtotal negativo en la base (CP-777 paso 5):** la base ya lo rechaza por otra regla, la del precio total no negativo. Un subtotal negativo nunca puede cumplir a la vez el total = subtotal − descuento, el descuento no negativo y el total no negativo: su propia restricción en la base es redundante, como en la venta. Por eso la prueba no puede fallar en esta corrida.

## 3. Corrección de una prueba

En CP-791, la prueba esperaba que la lista parcial sin sesión respondiera con una redirección común (302). El sistema hace lo correcto, como en el resto de las pantallas: a un pedido de HTMX con la sesión vencida, responde con la indicación de ir al inicio de sesión (`HX-Redirect`).
- Se corrigió lo esperado de la prueba, no el sistema. El caso no cambia, porque ya decía "lleva al inicio de sesión".
- Corrida de nuevo en la copia, la prueba falla solo por la vista sin implementar.

**Otro ajuste del código de las pruebas, antes de implementar.** El filtro de estado de las ventas son botones de opción, no una lista desplegable. Las pruebas de CP-782 leían el estado de las reservas como una lista desplegable: se cambiaron para leerlo como botones de opción, igual que en ventas. El caso no cambia. Corridas de nuevo en la copia, las 30 pruebas de la pantalla siguen fallando, por el mismo motivo.
