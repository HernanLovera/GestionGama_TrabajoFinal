# Pruebas — Fase roja 7 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 4, el catálogo de precios (D-825 a D-843) |
| **Pruebas** | `apps/proveedores/tests/test_catalogo.py` (CP-1485 a CP-1503) y `apps/proveedores/tests/test_vistas_catalogo.py` (CP-1504 a CP-1516), con `catalogos.py` |
| **Documentos de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) (decisiones y casos de la lectura y el procesamiento) y [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) (casos de las ventanas) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_3.md](Pruebas_Mutacion_Proveedores_3.md) |
| **Cambios en el proyecto** | Solo las pruebas y sus documentos, aprobados por el autor (14/11/2026). |

---

## 1. Ejecución

En el proyecto, sin cambios en el código: cada archivo de pruebas por separado.

## 2. Resultado

| Archivo | Resultado |
|---|---|
| `test_catalogo.py` | **0 ejecutados:** `ModuleNotFoundError: No module named 'apps.proveedores.catalogo'` (no existe el módulo de lectura). |
| `test_vistas_catalogo.py` | 16 ejecuciones: **14 fallan** (no hay campo del catálogo, la ventana ignora el archivo, `cargar_catalogo` no existe) y 2 pasan. |

**Las 2 que pasan, y por qué está bien:** CP-1510 (con otro dato inválido no queda un temporal ni se avisa) y CP-1511 (Cancelar no deja un temporal): verifican que algo no quede, y hoy no se guarda ningún temporal. Se cubren en la mutación.

**Próximo paso:** [Pruebas_FRoja_Proveedores_8.md](Pruebas_FRoja_Proveedores_8.md), en una copia con las piezas vacías.
