# Pruebas — Mutación 29 — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: confirmar una reserva con efectivo (paso 10c), después de cerrar los huecos de la mutación 28 |
| **Ejecución anterior** | [Pruebas_FVerde_Ventas_29.md](Pruebas_FVerde_Ventas_29.md) |
| **Método** | Los mutantes que sobrevivían, en tres copias en paralelo, como en la mutación 28. V11 ya no se aplica: sus líneas se quitaron del código. M04, M05 y M09 se volvieron a correr con CP-989. |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| M04 el stock justo no alcanza | **Detectado** | CP-989 |
| M05 no suma los items del mismo producto | Sobrevive (equivalente) | — |
| M09 el lote que no existe alcanza | Sobrevive (equivalente) | — |
| M13 no relee la reserva | **Detectado** | CP-986 |
| M18 obsoleta con la fecha de hoy | **Detectado** | CP-985 |
| M21 no bloquea los productos | **Detectado** | CP-982 |
| M23 bloquea la reserva antes | **Detectado** | CP-982 |
| M25 no vuelve a controlar el stock | **Detectado** | CP-981 |
| M36 no suma el stock del mismo producto | **Detectado** | CP-971 |
| M39 los demás no descuentan lotes | **Detectado** | CP-983 |
| M42 no relee al final | **Detectado** | CP-965 |
| D03 no actualiza el estado | **Detectado** | CP-984 |
| D04 no bloquea el lote | **Detectado** | CP-982 |
| F01 otro mensaje sin método | **Detectado** | CP-975 |
| V05 Aceptar no controla la confirmación | **Detectado** | CP-987 |
| V06 Volver no controla la confirmación | **Detectado** | CP-987 |
| V07 Confirmar cobro no controla la confirmación | Sobrevive (equivalente) | — |
| V15 el error del modelo como falla | **Detectado** | CP-988 |
| V16 sin el anuncio de la falla | **Detectado** | CP-979 |
| V23 sin el registro de la falla | **Detectado** | CP-979 |
| P03 la casilla con otro nombre | **Detectado** | CP-975 |
| P04 Confirmar cobro habilitado | **Detectado** | CP-975 |
| P05 la casilla no habilita | **Detectado** | CP-975 |
| P06 Confirmar cobro a otro paso | **Detectado** | CP-975 |
| P07 Aceptar a otro paso | **Detectado** | CP-974 |
| P08 Volver a otro paso | **Detectado** | CP-975 |
| P09 el cobro sin el método | **Detectado** | CP-975 |
| P12 Confirmar cobro se puede repetir | **Detectado** | CP-975 |

Con esto, de los 95 mutantes del paso 10c se detectan 91; V11 dejó de existir con sus líneas y los otros 3 (M05, M09 y V07) son equivalentes. No quedan huecos.

## 2. Los equivalentes

| Mutante | Por qué no se puede detectar |
|---|---|
| M05 no suma los items del mismo producto | Dos items del mismo producto solo existen en una reserva por expiración, y cada uno ya se controla contra su lote; los lotes nunca suman más que el stock. |
| M09 el lote que no existe alcanza | Todo lo que elimina un lote revisa las reservas y cancela en ese momento las que lo usaban (CP-981 lo mostró), y la confirmación controla el estado antes que el stock: nunca llega a controlar un lote que no existe. |
| V07 Confirmar cobro no controla la confirmación | El modelo hace los mismos controles al registrar y el aviso sale igual (CP-988 verifica ese camino). |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/segunda10c/`).
