# Pruebas — Mutación 3 — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: la lista con la búsqueda (paso 2 del plan, D-434 a D-440) |
| **Código mutado** | `apps/clientes/forms.py`, `apps/clientes/views/clientes.py`, el permiso en `apps/usuarios/servicios.py`, el botón del menú lateral y las plantillas de la pantalla |
| **Pruebas** | Todas las de `apps/clientes/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_3.md](Pruebas_FVerde_Clientes_3.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **23** |
| Detectados | **21** |
| Sobreviven | **2** |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| F01 un campo desconocido busca por DNI | Detectado | CP-862 |
| F02 la búsqueda conserva los espacios | Detectado | CP-858 |
| F03 sin los valores por defecto | Detectado | CP-862 |
| V01 no controla el permiso | Detectado | CP-851 |
| V02 la lista sin los dados de baja | Detectado | CP-853 |
| V03 el DNI cuenta los puntos | Detectado | CP-859 |
| V04 busca solo en el nombre | Detectado | CP-858 |
| V05 busca solo en el nombre o el apellido | Detectado | CP-858 (&quot;Carlos Ben&quot;) |
| V06 distingue mayúsculas | Detectado | CP-856 |
| V07 ordena solo por apellido | Detectado | CP-853 |
| V08 ordena por nombre | Detectado | CP-853 |
| V09 páginas de 16 | Detectado | CP-855 |
| V10 los enlaces copian la dirección recibida | Detectado | CP-862 |
| V11 el DNI sin puntos | Detectado | CP-854 |
| V12 al buscar devuelve la pantalla completa | Detectado | CP-860 |
| S01 el permiso solo para el gerente | Detectado | CP-852 |
| B01 el botón del menú sin controlar el permiso | Detectado | CP-852 |
| T01 el estado invertido | Detectado | CP-854 |
| T02 sin el mensaje de la lista vacía | Detectado | CP-857 |
| P01 el total de la pantalla sin singular | Sobrevive | — |
| P02 el selector sin la opción DNI | Detectado | CP-860 |
| R01 el total al buscar sin singular | Detectado | CP-856 |
| R02 al buscar no se actualiza el contador | Sobrevive | — |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| P01 el total de la pantalla sin singular | Al entrar a la pantalla, el encabezado dice &quot;1 clientes&quot;. | **Hueco.** CP-856 verifica el singular solo al buscar desde la pantalla (la respuesta de HTMX), no en la pantalla completa, que tiene su propio contador. |
| R02 al buscar no se actualiza el contador | La respuesta trae el total, pero sin la marca que lo hace reemplazar al contador del encabezado: en la pantalla queda el total anterior. | **Hueco.** CP-860 verifica que la respuesta sea solo la tabla, pero no que el contador llegue marcado para reemplazar al del encabezado (D-440). |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m3/`).
