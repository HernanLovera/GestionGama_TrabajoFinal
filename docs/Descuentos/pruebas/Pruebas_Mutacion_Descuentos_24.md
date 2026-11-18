# Pruebas — Mutación 24 — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes por fecha (D-410 a D-412) |
| **Código mutado** | `apps/descuentos/models.py` (`asociar_lotes` y la restricción de `Lote`) y la migración `0005_lote_fecha_unica.py` (la restricción en la base) |
| **Pruebas** | Todas las de `apps/descuentos/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_24.md](Pruebas_FVerde_Descuentos_24.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. La restricción de la base se muta en la migración, porque la base de pruebas se arma con las migraciones (se crea de nuevo en cada corrida). Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **14** |
| Detectados | **12** |
| Sobreviven | **2** |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| L01 no controla las fechas repetidas | Detectado | CP-806 (la base rechaza el segundo lote) |
| L02 el error de las fechas repetidas en la fecha | Detectado | CP-806 (el error no es general) |
| L03 otro texto para las fechas repetidas | Detectado | CP-806 |
| L04 borra todos y los crea de nuevo | Detectado | CP-805 (el lote A cambia de identificador) |
| L05 no actualiza la cantidad | Detectado | CP-805 (el lote B sigue con 10) |
| L06 actualiza solo si la cantidad es igual | Detectado | CP-805 |
| L07 no elimina los lotes que ya no están | Detectado | CP-314 |
| L08 crea un lote nuevo aunque la fecha exista | Detectado | CP-805 (la base rechaza la fecha repetida) |
| L09 no valida los lotes que no cambian | Detectado | CP-808 |
| L10 no recalcula el estado | Detectado | CP-534 (`poblar_descuentos`) |
| L11 aplica los cambios antes de controlar el total | Sobrevive | — |
| L12 devuelve solo los lotes recibidos | Sobrevive | — |
| G01 la base admite fechas repetidas | Detectado | CP-807 |
| G02 la fecha única en todos los descuentos | Detectado | CP-807 (paso 2) |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| L11 aplica los cambios antes de controlar el total | Actualiza, elimina y crea los lotes, y recién después controla que sumen el stock. | **Equivalente.** Todo ocurre dentro de la transacción de la carga: si el total no coincide, el rechazo la deshace y no queda ningún cambio. Lo que asegura el &quot;todo o nada&quot; es la transacción, y CP-809 lo verifica. |
| L12 devuelve solo los lotes recibidos | `asociar_lotes` devuelve la lista recibida, no los lotes como quedaron en la base. | **Hueco chico.** D-411 dice que la carga devuelve los lotes como quedaron, pero ninguna prueba lo verificaba (CP-313 solo cuenta dos). Hoy nadie usa lo devuelto, así que no tiene efecto visible. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/lotes/m24/mut_a.log`, `mut_b.log` y `mut_c.log`).

## 3. Cierre del hueco

Aprobado por el autor (07/11/2026): CP-805 verifica también lo que devuelve la carga (los tres lotes como quedaron en la base, con sus identificadores, cantidades y fechas). Ver [Pruebas_FRoja_Descuentos_26.md](Pruebas_FRoja_Descuentos_26.md).
