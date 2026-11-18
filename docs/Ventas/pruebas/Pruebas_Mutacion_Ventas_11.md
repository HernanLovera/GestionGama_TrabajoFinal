# Pruebas: verificación por mutación, Ventas, ejecución 11

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: pantalla de ventas (paso 6) |
| **Pruebas** | `apps/ventas/tests/test_vistas_ventas.py`, `test_vistas_detalle.py`, `test_vistas_historial.py` y `apps/comun/tests/test_estilos.py` |
| **Fase verde** | [Pruebas_FVerde_Ventas_11.md](Pruebas_FVerde_Ventas_11.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

Las mismas 33 mutaciones de la ejecución 10 ([Pruebas_Mutacion_Ventas_10.md](Pruebas_Mutacion_Ventas_10.md)), con las pruebas de CP-664 y CP-678 ajustadas.

## 2. Resultado

| Mutación | Cambio | Resultado |
|---|---|---|
| S01 a S02, S04 a S22 | (las de la ejecución 10) | Detectadas, por los mismos CP |
| S03 | la pestaña "Reservas" arma igual la lista | Sobrevive (equivalente) |
| S23 | la cantidad del historial sin formatear | **Detectada por CP-678** |
| T01 a T06, T08 a T10 | (las de la ejecución 10) | Detectadas, por los mismos CP |
| T07 | el contador de la pantalla completa siempre en plural | **Detectada por CP-664** |

**32 de 33 detectadas.** La que sobrevive, S03, es equivalente: sin la salida temprana, la pestaña "Reservas" arma la lista de ventas pero la plantilla no la muestra, así que la pantalla es la misma; solo se hacen consultas de más. Se mantiene la salida temprana.
