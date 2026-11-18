# Pruebas — Mutación 1 — Roles

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de roles: el modelo (paso 1 del plan, D-536) |
| **Pruebas** | `apps/roles/tests/test_models.py` y `apps/roles/tests/test_admin.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Roles_1.md](Pruebas_FVerde_Roles_1.md) |
| **Método** | 51 mutantes, cada uno un cambio pequeño en el código (el modelo, las dos migraciones, el punto de contacto y el admin), en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas de roles hasta la primera falla: si alguna falla, el mutante queda detectado. |

---

## 1. Resultado

**46 de 51 detectados.**

| Mutante | Cambio | Resultado | Prueba que lo detecta |
|---|---|---|---|
| P01 | El nombre del permiso no es único en la base | Detectado | CP-1060 |
| P02 | El gerente sin un permiso | Detectado | CP-1034 |
| P03 | El empleado con el permiso de la fórmula | Detectado | CP-1033 |
| P04 | La migración no avanza el contador de los id | Detectado | CP-1035 |
| P05 | Un permiso con otra descripción | Detectado | CP-1032 |
| P06 | El empleado con otra descripción | Detectado | CP-1033 |
| G01 | El rol de gerente es el del id 2 | Detectado | CP-1036 |
| N01 | El alta sin quitar los espacios del nombre | Detectado | CP-1038 |
| N02 | El alta sin quitar los espacios de la descripción | Detectado | CP-1038 |
| N03 | El alta sin controlar los permisos | Detectado | CP-1042 |
| N04 | El error de los permisos se informa solo | Detectado | CP-1043 |
| N05 | El alta no vuelve a validar cuando la base la rechaza | Detectado | CP-1045 |
| N06 | El alta no guarda los permisos | Detectado | CP-1037 |
| N07 | El alta sin validar | Detectado | CP-1039 |
| C01 | La unicidad distingue mayúsculas (modelo) | Detectado | CP-1044 |
| C02 | La unicidad cuenta los dados de baja (modelo) | Detectado | CP-1044 |
| C03 | La unicidad distingue mayúsculas (base) | Detectado | CP-1059 |
| C04 | La unicidad cuenta los dados de baja (base) | Detectado | CP-1044 |
| C05 | El nombre repetido se informa como error general | Detectado | CP-1044 |
| C06 | La unicidad no tiene en cuenta la baja que el formulario no edita | Detectado | CP-1062 |
| M01 | La modificación sin bloquear | Detectado | CP-1056 |
| M02 | La modificación sin releer | Detectado | CP-1056 |
| M03 | Se modifica el rol de gerente | Detectado | CP-1049 |
| M04 | Se modifica un rol dado de baja | Detectado | CP-1050 |
| M05 | La modificación sin quitar los espacios | Detectado | CP-1046 |
| M06 | La modificación sin validar | Detectado | CP-1047 |
| M07 | La modificación no vuelve a validar cuando la base la rechaza | **Sobrevive** | — |
| M08 | La modificación guarda todos los datos del rol | **Sobrevive** | — |
| B01 | La baja sin bloquear | Detectado | CP-1056 |
| B02 | La baja sin releer | Detectado | CP-1056 |
| B03 | Se da de baja el rol de gerente | Detectado | CP-1053 |
| B04 | Se da de baja un rol ya dado de baja | Detectado | CP-1054 |
| B05 | La baja no revoca el rol | Detectado | CP-1051 |
| B06 | La revocación, fuera de la transacción de la baja | Detectado | CP-1052 |
| B07 | Si la revocación falla, el rol en uso no se relee | **Sobrevive** | — |
| D01 | Se elimina el rol de gerente | Detectado | CP-1055 |
| D02 | No se elimina ningún rol | **Sobrevive** | — |
| S01 | El punto de contacto lanza un error | Detectado | CP-1057 |
| A01 | El admin agrega roles | Detectado | CP-1061 |
| A02 | El admin borra roles | Detectado | CP-1061 |
| A03 | El admin modifica el rol de gerente | Detectado | CP-1063 |
| A04 | El admin modifica un rol dado de baja | Detectado | CP-1063 |
| A05 | El admin guarda sin la operación del modelo | **Sobrevive** | — |
| A06 | El admin edita los permisos del rol | Detectado | CP-1062 |
| A07 | La acción no informa el rechazo | Detectado | CP-1064 |
| A08 | La acción no informa la baja | Detectado | CP-1064 |
| A09 | El admin sin la búsqueda | Detectado | CP-1065 |
| A10 | El admin sin el filtro | Detectado | CP-1065 |
| A11 | El admin modifica permisos | Detectado | CP-1061 |
| A12 | El admin agrega permisos | Detectado | CP-1061 |
| A13 | El admin borra permisos | Detectado | CP-1061 |

## 2. Los que sobreviven

| Mutante | Por qué sobrevive | Qué se propone |
|---|---|---|
| M07 | Ningún caso hace dos modificaciones simultáneas que pongan el mismo nombre a dos roles distintos: la segunda daría un error de la base en lugar del mensaje. | Un caso nuevo con dos conexiones. |
| M08 | **Equivalente.** La modificación guarda con el rol bloqueado y releído, así que guardar todos los datos escribe los mismos valores que ya tiene la base. | Nada. |
| B07 | CP-1052 mira el rol en la base, pero no el objeto con el que se pidió la baja: si la revocación falla, ese objeto seguiría diciendo que está dado de baja. | Un paso más en CP-1052. |
| D02 | Ningún caso controla que un rol que no es el de gerente se pueda borrar por código (respuesta del autor, 09/11/2026). | Un caso nuevo. |
| A05 | Ningún caso controla que el admin guarde con la operación del modelo: sin ella, si otro usuario da de baja el rol mientras se lo modifica desde el admin, el admin lo reactiva. | Un caso nuevo, como CP-1019 en clientes. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_roles1_*.txt`).
