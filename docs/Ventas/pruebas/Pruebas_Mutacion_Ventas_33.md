# Pruebas — Mutación 33 — Ventas

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de ventas: el admin (paso 11), con el admin de clientes, después de cerrar los huecos de la mutación 32 |
| **Pruebas agregadas** | CP-1013 (ventas) y CP-1017 (clientes), ajustados; CP-1018 y CP-1019 (clientes), nuevos (aprobados por el autor, 09/11/2026) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_32.md](Pruebas_Mutacion_Ventas_32.md) |
| **Método** | Los 8 mutantes que sobrevivían, en tres copias en paralelo, como en la mutación 32. Las pruebas agregadas no podían fallar en el proyecto, porque la implementación ya existía: su fase roja es esta corrida, en la que cada una falla con su mutante. |

---

## 1. Resultado

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| A19 sin el filtro por estado de las ventas | Detectado | CP-1013 |
| A20 sin el filtro por método | Detectado | CP-1013 |
| A22 sin el filtro de las reservas | Detectado | CP-1013 |
| A23 sin el filtro de las órdenes | Detectado | CP-1013 |
| C09 guarda sin la operación del modelo | Detectado | CP-1019 |
| C13 sin la acción de la baja | Detectado | CP-1017 |
| C14 sin la búsqueda de clientes | Detectado | CP-1018 |
| C15 sin el filtro por la baja | Detectado | CP-1018 |

Con esto, los 41 mutantes del paso 11 se detectan. No quedan huecos.

En la fase verde 33, las pruebas agregadas pasan con el código del proyecto.

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/segunda11/`).
