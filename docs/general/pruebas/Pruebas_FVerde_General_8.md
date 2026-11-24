# Pruebas — Fase verde 8 (TDD) — Rendimiento y recorridos completos

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulos** | Inventario: el rendimiento de la modificación de la fórmula (D-1296). Proveedores: los recorridos completos de CU-27, CU-28 y CU-32 (D-1298). Todos los módulos con un alta: su rendimiento (D-1297). |
| **Pruebas** | CP-2263 (`apps/inventario/tests/test_vistas_formula.py`); CP-2264 (`apps/proveedores/tests/test_buzon.py`), CP-2265 (`test_vistas_abm.py`) y CP-2266 (`test_vistas_consulta_manual.py`); CP-2267 a CP-2274 (`apps/comun/tests/test_rendimiento_altas.py`) |
| **Ejecución anterior** | [Pruebas_FVerde_General_7.md](Pruebas_FVerde_General_7.md) |
| **Cambios en el proyecto** | Los documentos y las pruebas aprobados por el autor (respuesta 1247, 24/11/2026), con las decisiones de las respuestas 1225 a 1246. Sin cambios en el código del sistema. |

---

## 1. Sin fase roja

Las pruebas verifican lo que el sistema ya hace: los recorridos completos de tres casos de uso y el tiempo de operaciones que ya existen. No hubo código que implementar, así que no hubo fase roja: las pruebas se copiaron al proyecto y se corrieron una vez, como fase verde.

## 2. Ejecución

En el proyecto, creando la base de prueba, solo las pruebas de los módulos que cambian: `pytest apps/comun apps/inventario apps/proveedores --create-db`. Los hooks (black, ruff y bandit) pasan.

## 3. Resumen

- **1717 pasan y ninguna falla.**
- Pasan las 12 pruebas nuevas: la de la fórmula, los tres recorridos y las ocho altas.

## 4. Tiempos medidos en la copia

Medidos en la copia del proyecto, al preparar las pruebas, en la PC:

| Caso | Operación | Límite | Tiempo |
|---|---|---|---|
| CP-2263 | Modificar la fórmula: 1000 productos y 200 fraccionados | 2 minutos | 44,6 s |
| CP-2267 | Alta de un producto | 5 s | 0,84 s |
| CP-2268 | Alta de un proveedor | 5 s | menos de 0,3 s |
| CP-2269 | Confirmar un registro | 5 s | 0,91 s |
| CP-2270 | Alta de un rol | 5 s | menos de 0,3 s |
| CP-2271 | Registrar una venta | 5 s | 0,30 s |
| CP-2272 | Alta de un descuento por plazo, con la promoción a 200 clientes | 5 s | 1,10 s |
| CP-2273 | Crear un pedido | 5 s | menos de 0,3 s |
| CP-2274 | Alta de un cliente | 5 s | menos de 0,3 s |

## 5. Lo que se encontró al preparar las pruebas

| Hallazgo | Qué se decidió |
|---|---|
| Generar un informe de dos meses con 500 ventas tardó 16,5 s, y un reporte de auditoría con 1000 logs, 149,5 s. Casi todo el tiempo del reporte se va en convertir el HTML a PDF con WeasyPrint (127,8 s de 1000 logs, unos 0,12 s por log), y no depende del estilo. | Las dos operaciones corren en segundo plano y llegan por correo: no se miden (respuesta 1246). |
| El recálculo de la fórmula tardó 44,6 s con un límite de 60. | El límite pasa a 2 minutos (respuesta 1245). Se va a medir también en el servidor, que tiene menos procesador. |
| Corridas después de las altas, una consulta de control de la prueba de la fórmula quedó trabada más de media hora: después de cargar y deshacer miles de filas, la base eligió un plan muy malo para una subconsulta. Era la prueba, no el sistema. | La prueba controla los 40 productos omitidos por su lista de números, sin subconsulta. Las nueve pruebas corridas juntas pasan en 3 minutos y medio. |
