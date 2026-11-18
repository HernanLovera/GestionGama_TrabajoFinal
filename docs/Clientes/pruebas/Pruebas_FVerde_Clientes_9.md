# Pruebas — Fase verde 9 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de clientes: la reserva del cliente desde el enlace (paso 5 del plan) |
| **Pruebas** | Todas las del proyecto; detalle de CP-908 a CP-936 y de CP-583 (ventas) |
| **Ejecuciones anteriores** | [Pruebas_FRoja_Clientes_9.md](Pruebas_FRoja_Clientes_9.md), [Pruebas_FRoja_Clientes_10.md](Pruebas_FRoja_Clientes_10.md), [Pruebas_FRoja_Clientes_11.md](Pruebas_FRoja_Clientes_11.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (08/11/2026), verificada antes en una copia (suite completa, `check`, `makemigrations --check` y hooks de pre-commit) y aplicada con respaldo de los archivos reemplazados. **Ventas:** `ItemReserva.fecha_expiracion_lote` con su regla y la migración `0005_item_reserva_fecha_lote` (aplicada también en la base real con la autorización del autor, después de respaldarla en `respaldos/gamagestion_antes_item_reserva_fecha_lote_20261108.dump`, 38 tablas con datos). **Clientes:** el alta de la reserva (`EnlaceReserva.abrir` y `reservar`, con sus funciones), `ReservaClienteForm`, las cuatro vistas y direcciones de la página, sus plantillas, `reservar.css` y `reservar.js`; `por_peso` pasó de `tasks.py` a `models.py`. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina, y aparte las pruebas de clientes con CP-936 |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2237** |
| Pasaron (`.`) | **2231** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

CP-936 se agregó mientras corría la suite: se corrió después, con las demás pruebas de clientes (191 pasan, ninguna falla).

## 2. Casos

| CP | Resultado |
|---|---|
| CP-908 a CP-929 y CP-936 (la página del enlace) | PASARON |
| CP-930 a CP-935 (el alta de la reserva y las operaciones simultáneas) | PASARON |
| CP-583 (ventas, el item de reserva con descuento por expiración) | PASÓ |

## 3. Lo que apareció en la copia, antes de aplicar

- **Un error real:** CP-927 (paso 5) encontró que una cantidad enorme escrita a mano hacía desbordar el cálculo del total de la fila y la página respondía con un error del servidor. Se corrigió: el total de esa fila es 0 y se informa que no hay unidades suficientes.
- **Un ajuste de la prueba:** la ayuda que lee el texto de la página separaba con un espacio la palabra resaltada ("¡listo, carlos ! tu reserva"). Ahora quita las etiquetas `span` sin separar.

## 4. Cobertura

| Archivo | Cobertura | Líneas sin ejecutar |
|---|---|---|
| `apps/clientes/models.py` | 99 % | Dos anteriores al paso: el `__str__` de `EnlaceReserva` y un caso del alta de cliente. |
| `apps/clientes/forms.py` | 95 % | Anteriores al paso (el alta y la modificación de clientes). |
| `apps/clientes/tasks.py` | 100 % | — |
| `apps/clientes/views/clientes.py` | 97 % | Anteriores al paso; y tres resguardos de `aplicar_reserva` que solo se ejecutarían si algo cambiara otra vez entre el registro fallido y la nueva lectura (ver la mutación). |

El script de la página (`reservar.js`) no lo ejecutan las pruebas (D-470): lo verifica el autor a mano.
