# Pruebas — Fase verde 7 (TDD) — General

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Datos de ejemplo: los comandos `poblar_clientes` y `poblar_ventas` (D-1090 a D-1098) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2003 a CP-2010 |
| **Documentos de pruebas** | [PRUEBAS_datos_de_ventas.md](PRUEBAS_datos_de_ventas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_General_7.md](Pruebas_FRoja_General_7.md) |
| **Implementación** | [IMPL-190](../implementaciones/IMPL-190_datos_de_ventas.md) |
| **Cambios en el proyecto** | Los dos comandos (`apps/clientes/management/commands/poblar_clientes.py` y `apps/ventas/management/commands/poblar_ventas.py`, con los `__init__.py` de sus carpetas), aprobados por el autor con sus funciones internas (respuesta 795), y la corrección de CP-2006 en el documento y en la prueba. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2092 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1778 pasan).

**3870 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 8 pruebas que fallaban o no cargaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Lo que cambió al implementar

- **CP-2006** (aprobado con la implementación, respuesta 795): revisaba también los renglones de las ventas de las reservas. Esos renglones copian los de la reserva, con el descuento del día en que se hizo, aunque al confirmarla ya no se aplique (es lo que hace la confirmación del sistema); los revisa CP-2009. CP-2006 revisa ahora solo los de las ventas comunes; el historial sigue contando todos.
- **Los productos de la liquidación** no se venden sin ella del 01/08 al 15/08 ni entran en las reservas: si no, una venta de varios renglones o la venta de una reserva podrían llevar la liquidación.
- **`--limpiar` borra los archivos de los informes en el momento**, no al confirmar la transacción.
