# Pruebas — Mutación 1 — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el modelo (paso 1 del plan, D-422 a D-433) |
| **Código mutado** | `apps/clientes/models.py` y la migración `0002_reglas_del_cliente.py` (la unicidad del teléfono en la base) |
| **Pruebas** | Todas las de `apps/clientes/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_1.md](Pruebas_FVerde_Clientes_1.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. La unicidad del teléfono se muta en la migración, porque la base de pruebas se arma con las migraciones. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **32** |
| Detectados | **29** |
| Sobreviven | **3** (1 equivalente) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| R01 el nombre admite dígitos | Detectado | CP-829 |
| R02 el nombre sin la ü | Sobrevive | — |
| R03 el apellido admite cualquier carácter | Detectado | CP-829 |
| R04 el nombre admite 60 caracteres | Detectado | CP-830 |
| R05 el DNI puede empezar con 0 | Detectado | CP-831 |
| R06 el DNI de 6 dígitos | Detectado | CP-831 |
| R07 el DNI con dígitos de otros sistemas | Detectado | CP-831 |
| R08 el teléfono de 9 dígitos | Detectado | CP-832 |
| R09 el teléfono de 16 dígitos | Detectado | CP-832 |
| R10 el teléfono con dígitos de otros sistemas | Detectado | CP-832 |
| R11 el correo admite localhost | Detectado | CP-834 |
| R12 el correo admite una dirección IP | Detectado | CP-834 |
| R13 otro texto del largo del correo | Detectado | CP-834 |
| R14 el teléfono vuelve a ser único en la base | Detectado | CP-828 (los tres clientes comparten el teléfono) |
| U01 el DNI repetido sin (dado de baja) | Detectado | CP-836 |
| U02 un cliente dado de baja no cuenta | Detectado | CP-836 |
| U03 el cliente choca con su propio DNI | Detectado | CP-839 |
| U04 el alta simultánea informa el error de la base | Detectado | CP-838 |
| U05 el alta valida también la unicidad de Django | Sobrevive | — |
| A01 el alta no quita los espacios del nombre | Detectado | CP-826 |
| A02 el alta no quita los espacios del DNI | Detectado | CP-826 |
| A03 el alta no quita los espacios del teléfono | Detectado | CP-826 |
| A04 la modificación no quita los espacios del correo | Detectado | CP-840 |
| A05 la modificación no guarda el teléfono | Detectado | CP-839 |
| A06 se modifica un cliente dado de baja | Detectado | CP-843 |
| A07 la modificación no bloquea al cliente | Detectado | CP-848 |
| A08 un rechazo de la modificación deja los datos en memoria | Sobrevive | — |
| B01 las reservas pendientes sin orden | Detectado | CP-844 |
| B02 todas las reservas cuentan como pendientes | Detectado | CP-844 |
| B03 la baja no controla las reservas pendientes | Detectado | CP-846 |
| B04 se da de baja dos veces | Detectado | CP-847 |
| B05 la baja no relee al cliente | Detectado | CP-848 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| U05 el alta valida también la unicidad de Django | El alta controla además la unicidad propia de Django. | **Equivalente.** Django no controla la unicidad de un dato que ya tiene un error, y el DNI repetido ya tiene el error del modelo: el resultado es el mismo. |
| R02 el nombre sin la ü | El nombre deja de admitir la ü. | **Hueco.** CP-828 usa la ü solo en el apellido (Güemes, AGÜERO PEÑA); ningún nombre la lleva. |
| A08 un rechazo de la modificación deja los datos en memoria | Si la modificación se rechaza, el cliente en memoria queda con los datos rechazados (en la base no cambia nada). | **Hueco.** CP-841 verifica el cliente releyéndolo de la base, no el que tiene en memoria quien llamó a la operación. D-429 dice que si algún dato es inválido no cambia nada. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m1/`).
