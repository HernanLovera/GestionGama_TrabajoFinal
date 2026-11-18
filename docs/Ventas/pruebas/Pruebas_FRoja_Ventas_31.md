# Pruebas — Fase roja 31 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 06/11/2026 |
| **Módulo** | Gestión de ventas: cancelar una reserva (paso 10a) |
| **Pruebas** | Las mismas de [Pruebas_FRoja_Ventas_30.md](Pruebas_FRoja_Ventas_30.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_30.md](Pruebas_FRoja_Ventas_30.md) |
| **Cambios en el proyecto** | Ninguno: se corrió en una copia. Después de la primera corrida se corrigieron en el proyecto dos verificaciones de la prueba de CP-797 (ver la sección 3). |

---

## 1. El esqueleto de la copia

La copia tiene solo lo necesario para que las pruebas puedan correr, sin las reglas:
- **`Reserva.cancelar`** existe, pero no hace nada: devuelve la reserva sin cambiarla ni controlar su estado.
- **Las direcciones `reservas/<pk>/cancelar/` y `reservas/<pk>/cancelar/aplicar/`** existen, con una vista que responde vacía a cualquier pedido, sin pedir la sesión ni el permiso.
- **El botón &quot;Cancelar reserva&quot;** pide la ventana, sin mirar el permiso.

## 2. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 24 |
| Pasan | 3 |

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| Cancelar una reserva pendiente y que no cambie el resto (CP-792, CP-793) | 2 | La reserva sigue &quot;Pendiente&quot;. |
| Reservas que no se cancelan y lecturas anteriores (CP-794, CP-796) | 5 | No se rechaza la cancelación (`DID NOT RAISE ValidationError`). |
| Dos cancelaciones simultáneas (CP-795) | 1 | La segunda no espera a la primera: no hay bloqueo. |
| El botón según el permiso (CP-797) | 1 | Sin el permiso, el botón sigue apareciendo. |
| La ventana y los avisos (CP-798, CP-799) | 4 | La respuesta está vacía: no hay datos, pregunta ni aviso. |
| Cancelar, los rechazos y el doble envío (CP-800, CP-801) | 5 | No se recarga la página, no se anuncia nada y no se informan los avisos. |
| El cambio entre el control y la cancelación (CP-802) | 2 | No se informa el aviso. |
| Acceso (CP-803 pasos 1 a 3) | 3 | La vista no pide la sesión ni el permiso y acepta cualquier método. |
| Falla inesperada (CP-804) | 1 | No se recarga ni se anuncia la falla. |

Se revisó el motivo de cada falla: viene de lo que falta implementar.

**Lo que pasa en el esqueleto, y por qué está bien:**
- **Las direcciones (CP-797, CP-798):** el esqueleto ya las define con su forma final.
- **Sin el token CSRF (CP-803 paso 4):** el sistema rechaza cualquier POST sin el token, también el del esqueleto.
- **CP-781:** el botón &quot;Cancelar reserva&quot; del esqueleto ya pide su ventana.

## 3. Corrección de una prueba

En la primera corrida, la prueba de CP-797 falló por un error propio:
- **Los botones de la fila.** Esperaba que la fila de una reserva pendiente tuviera solo &quot;Confirmar&quot; y &quot;Cancelar reserva&quot;, pero la fila también tiene &quot;Ver productos (N)&quot;. Se agregó ese botón a lo esperado. El caso no cambia.
- **La dirección de la cancelación.** Para comprobar que la dirección no aparece sin el permiso, buscaba el texto &quot;/cancelar/&quot; en toda la página. Ese texto también puede ser parte de otras direcciones, como la de cancelar el registro de una venta. Ahora busca la dirección de cancelar una reserva (`/ventas/reservas/<clave>/cancelar/`).

Corrida de nuevo en la copia, la prueba falla solo porque el botón aparece sin el permiso.

**Corrección del documento.** La precondición de CP-793 no decía que los lotes de LAT001 son de su descuento por expiración (&quot;Liquidación látex&quot;) ni cuándo vencen. Se completó, sin cambiar los pasos ni lo esperado.
