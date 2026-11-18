# Pruebas: verificación por mutación, General, ejecución 3

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Alcance** | Hojas de estilo de las pantallas |
| **Pruebas** | `apps/comun/tests/test_estilos.py` |
| **Fase verde** | [Pruebas_FVerde_General_3.md](Pruebas_FVerde_General_3.md) |
| **Cambios en el proyecto** | **Ninguno.** Cada mutación se aplicó y se deshizo; los archivos quedaron iguales a los aprobados. |

---

## 1. Método

Se aplicó cada mutación por separado sobre las hojas que cargan las plantillas y se corrieron las pruebas de las hojas de estilo. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Cambio | CP que la detectan | Resultado |
|---|---|---|---|
| E1 | `base.html` no carga `pantallas.css` | CP-682, CP-683 | Detectada |
| E2 | La pantalla de descuentos vuelve a cargar `inventario.css` | CP-683 | Detectada |
| E3 | La pantalla de inventario carga `descuentos.css` | CP-682 | Detectada |
| E4 | La pantalla de inventario no carga `inventario.css` | CP-682 | Detectada |
| E5 | La pantalla de descuentos no carga `descuentos.css` | CP-683 | Detectada |
| E6 | La pantalla de inventario carga `ventas.css` | CP-682 | Detectada |

**6 de 6 detectadas.**
