# IMPL-190: los datos de ejemplo de clientes, ventas y reservas

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulos** | Clientes y ventas (los comandos de datos de ejemplo) |
| **Tipo de cambio** | Pedido del autor (antes del paso 5 de informes), con TDD para los comandos |
| **Aprobado por** | Autor del proyecto (21/11/2026): las respuestas 781 a 792 (con los datos de los dos clientes), el documento (793), las pruebas (794), la implementación con sus funciones internas y la corrección de CP-2006 (795), y la mutación (796) |
| **Decisiones** | D-1090 a D-1099 ([PRUEBAS_datos_de_ventas.md](../pruebas/PRUEBAS_datos_de_ventas.md)) |
| **Pruebas** | CP-2003 (`apps/clientes/tests/test_comandos.py`) y CP-2004 a CP-2010 (`apps/ventas/tests/test_comandos.py`) |

---

## 1. Qué se resolvió

- **`poblar_clientes`** da de alta los dos clientes que dictó el autor, con `Cliente.crear`, sin mandar correos. Omite al que ya existe.
- **`poblar_ventas`** carga ventas y reservas del 01/05/2026 al 20/11/2026, todas del gerente, con semilla fija y en orden de fecha:
  - **Ventas comunes:** 50 por mes y 33 en noviembre (333). Se guardan con `Venta.guardar_venta`, que calcula los importes, la ganancia y el historial como el sistema, sin tocar el stock. Llevan el descuento por plazo vigente de mayor porcentaje.
  - **"Liquidación de invierno":** 60 %, del 01/08 al 15/08, sobre 30 productos. Deja ventas de un solo renglón bajo costo y al final se desactiva.
  - **Anuladas:** 17 ventas comunes, con su pérdida por anulación.
  - **Reservas:** de 10 a 20 por mes, de los dos clientes. El 80 % se confirma con `registrar_venta`, que genera su venta; el resto se cancela o vence. Ninguna queda pendiente.
- **Si falta el gerente, el inventario o los clientes,** `poblar_ventas` avisa qué falta y no carga nada.
- **Sin `--limpiar`,** si ya hay ventas, avisa y no carga nada. **Con `--limpiar`** borra antes los informes (con sus archivos), las ventas, las reservas y la liquidación.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/clientes/management/commands/poblar_clientes.py` (con los `__init__.py` de sus carpetas) | Nuevo. |
| `apps/ventas/management/commands/poblar_ventas.py` (con los `__init__.py` de sus carpetas) | Nuevo. |
| Pruebas | Nuevos: `apps/clientes/tests/test_comandos.py` y `apps/ventas/tests/test_comandos.py`. |
| Documentos | Nuevo: [PRUEBAS_datos_de_ventas.md](../pruebas/PRUEBAS_datos_de_ventas.md), con D-1090 a D-1099 y CP-2003 a CP-2010 (CP-2006 corregido al implementar). |

## 3. Registros

- [Pruebas_FRoja_General_7.md](../pruebas/Pruebas_FRoja_General_7.md): 2 fallan y 6 no cargan (no existen los comandos).
- [Pruebas_FVerde_General_7.md](../pruebas/Pruebas_FVerde_General_7.md): en la suite completa, 3870 pasan, ninguna falla y 1 queda omitida (CP-281).
- [Pruebas_Mutacion_General_7.md](../pruebas/Pruebas_Mutacion_General_7.md): 34 de 36 detectados. V06 y S05 quedan sin cubrir, por decisión del autor.

## 4. La base real (D-1099)

Con el permiso del autor (respuesta 797, 21/11/2026):

- **Respaldo antes de limpiar:** `respaldos/gamagestion_antes_de_limpiar_20261121.dump`.
- **Ensayo:** el respaldo se restauró en una base aparte (`ensayo_limpieza`). Ahí se corrieron la limpieza y los cinco comandos, con los archivos en una carpeta temporal para no borrar los del disco, y se verificó el resultado.
- **Se borró:**
  - informes, ventas, reservas, órdenes de pago e historial de descuentos;
  - clientes y sus enlaces de reserva;
  - pedidos, proveedores, consultas y catálogos (con `poblar_inventario --limpiar`);
  - descuentos, productos (con sus lotes y su historial) y clasificaciones;
  - registros, sesiones y los roles de ejemplo.
- **Quedó:** el superusuario gerente (id 1), los roles Gerente y Empleado, los 40 permisos y la fórmula de cálculo.
- **Se cargó:**
  - 1000 empaquetados y 492 fraccionados, con el catálogo nuevo del autor (438 nombres con la marca), y 96 sin stock, 199 con stock bajo y 705 con stock ideal;
  - 30 descuentos de ejemplo, más la "Liquidación de invierno", inactiva;
  - los roles Cajero, Repositor y Encargado de descuentos;
  - los dos clientes;
  - 333 ventas comunes (17 anuladas) y 103 reservas (82 confirmadas, con su venta; ninguna pendiente).
- **Verificación:**
  - ninguna reserva termina después del 20/11/2026 a las 19:59;
  - los 51 renglones por peso son de a 0,5 kg (lo que V06 y S05 no cubrían);
  - las 8 ventas con la liquidación tienen pérdida;
  - el cálculo del informe de mayo a octubre da 355 ventas exitosas y 16 anuladas, $ 147.566.008,37 de facturación, margen 53,5 %, $ 160.222,08 de pérdidas bajo costo y $ 2.544.571,59 de pérdidas por anulaciones.
- **Después, a pedido del autor,** se borraron los 8 archivos viejos de `media/catalogos/` (ningún registro los usaba) y la base de ensayo `ensayo_limpieza`.

## 5. Pendiente

- **Los 15 descuentos por plazo de `poblar_descuentos`** están activos y, si corre Celery, cada vez que empieza uno mandan el correo de promoción a los clientes, que tienen correos reales.
