# Pruebas — Fase verde 4 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 4, el PDF del informe y su registro (D-1081 a D-1089) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1994 a CP-2002 (`apps/informes/tests/test_pdf.py`) |
| **Documentos de pruebas** | [PRUEBAS_informes_pdf.md](PRUEBAS_informes_pdf.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_4.md](Pruebas_FRoja_Informes_4.md) |
| **Implementación** | [IMPL-189](../implementaciones/IMPL-189_pdf_del_informe.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor después de ver los PDF de muestra (respuesta 778): `siguiente_codigo` con el campo opcional, `InformeVenta.generar`, `apps/informes/pdf.py` y la plantilla `informes/informe.html`; la corrección de D-1086 (el PDF lleva el código y se arma dentro de la transacción, después de tomarlo). Después, las comprobaciones de la mutación (respuestas 779 y 780). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2091 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1771 pasan).

**3862 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 9 pruebas que no cargaban en la fase roja; las de ventas, reservas, pedidos y consultas que usan `siguiente_codigo` siguen pasando. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Lo que cambió al implementar

- **D-1086:** decía que el PDF se arma antes de la transacción; el PDF lleva el código del informe en sus datos, y el código se toma dentro de la transacción (con el bloqueo). Se corrigió (aprobado con la implementación, respuesta 778): en la transacción, el código, el PDF y el guardado; si el PDF o el guardado fallan, no queda nada, tampoco el archivo.
- **Los gráficos se insertan con `|safe` en la plantilla**, no con `mark_safe` en Python: el hook bandit rechaza `mark_safe` (B703 y B308); el SVG lo arma el sistema con sus textos escapados.
- **Los espacios de la plantilla**, ajustados al ver los PDF de muestra para que el mensual entre en 3 páginas (la sección 4 pasaba a otra hoja) y los montos no se corten en dos renglones.

## 3. Después de la mutación

Con las comprobaciones de CP-2000 y CP-2002 (respuestas 779 y 780): `pytest apps/informes`, **52 pasan.** El hook black pasa.
