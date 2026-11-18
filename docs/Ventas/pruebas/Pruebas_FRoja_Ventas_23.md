# Pruebas — Fase roja 23 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 01/11/2026 |
| **Módulo** | Gestión de ventas: corrección del registro con formularios, huecos de la mutación 16 |
| **Pruebas** | `apps/ventas/tests/test_vistas_registro.py`: CP-693 (paso 3 nuevo), CP-702 (ajustado) y CP-774 (nuevo) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (D-394, D-395, sección 7) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_16.md](Pruebas_Mutacion_Ventas_16.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la mutación 16 sobrevivieron tres mutantes. El autor decidió:
- **F02:** la cantidad acepta la coma (2,5) y el punto (2.5) decimal (D-394). CP-693 suma el paso con punto, y el paso con coma ahora se escribe de verdad con coma.
- **F13:** el comentario se guarda sin los espacios del principio y del final (D-395). CP-702 confirma con un comentario con espacios en los extremos y verifica que se guarde sin ellos.
- **R03:** se agrega CP-774, que verifica que volver y quitar un producto informen el error en lo cargado cuando lo cargado ya no se puede armar.

## 2. Ejecución

| Corrida | Ejecuciones | Fallan | Pasan | Por qué |
|---|---|---|---|---|
| En el proyecto | 3 | **1** | 2 | CP-702 falla: el comentario se guarda con los espacios (`'  Paga con ...'`). Falta implementar D-395. CP-693 y CP-774 pasan, porque el proyecto ya hace lo que piden (lo que la mutación 16 dejó sin probar). |
| En una copia, con el mutante F02 (sin la coma) | registro y cobro, hasta la primera falla | **1** | — | Falla CP-693 (`test_escanear_varias_veces_suma`). |
| En una copia, con el mutante R03 (lo cargado sin armar no se controla) y D-395 ya implementada | registro y cobro, hasta la primera falla | **1** | — | Falla CP-774. Una primera corrida sin D-395 se detuvo antes en CP-702, así que no servía para CP-774; se repitió con D-395 implementada en la copia. |

Se revisó el motivo de cada falla: todas vienen de lo que falta implementar o de la falla introducida por el mutante. Ninguna prueba falla por un error propio.
