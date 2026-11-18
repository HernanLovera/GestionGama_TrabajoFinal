# IMPL-144: Los datos de ejemplo y la base limpia

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulos** | Inventario, descuentos y roles (los comandos de datos de ejemplo) y la base real |
| **Tipo de cambio** | Pedido del autor, con TDD para los comandos |
| **Aprobado por** | Autor del proyecto: limpiar la base real dejando solo el usuario gerente, los roles Gerente y Empleado, los permisos y la fórmula; `poblar_inventario` con los artículos de `apps/inventario/management/articulos_ferreteria.md` (código sin guion, fraccionado con F, stock al azar, lotes, sin dados de baja, un solo producto con unidades por cargar); `poblar_descuentos` con 30 descuentos; el comando nuevo `poblar_roles` con Cajero, Repositor y Encargado de descuentos; los nombres (`leer_catalogo`, `_clasificacion`, `CATALOGO`, `TIPOS_DE_MEDICION`, `CANTIDAD_POR_EXPIRACION`, `poblar_roles`, `test_comandos.py` de roles y las ayudas de las pruebas); los cierres de la mutación (CP-532, pasos 3 y 4); el respaldo, la limpieza y la carga de la base real |
| **Decisiones** | D-757, D-758 (modelo de descuentos), D-759 (modelo de roles) |
| **Registros** | [Fase roja 4](../pruebas/Pruebas_FRoja_General_4.md), [fase verde 4](../pruebas/Pruebas_FVerde_General_4.md), [mutación 4](../pruebas/Pruebas_Mutacion_General_4.md) |

---

## 1. Qué se resolvió

- **`poblar_inventario`** carga los artículos del catálogo `apps/inventario/management/articulos_ferreteria.md`, en su orden, con todos sus datos. El código va sin el guion (TOR-0063 → TOR0063) y el fraccionado lleva una F al final. El stock, el umbral y la reposición, que el archivo no trae, se eligen al azar con una semilla fija. Los expirables con stock tienen todos sus lotes, salvo uno (ADH0001), que queda con unidades por cargar para ver el aviso. Ningún producto queda dado de baja. `--cantidad N` carga los primeros N; una categoría, marca, modelo o tamaño que ya existe con otras mayúsculas se usa.
- **`poblar_descuentos`** carga 30 descuentos: 15 por plazo (algunos desactivados, algunos que cruzan el fin de año) y 15 por expiración (algunos activos y algunos inactivos).
- **`poblar_roles`** (nuevo) carga Cajero (ventas y clientes), Repositor (inventario, sin la fórmula) y Encargado de descuentos (descuentos y ver el inventario), sin usuarios.
- **La base real** quedó limpia y cargada de nuevo (ver la sección 4).

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/management/commands/poblar_inventario.py` | Reescrito: lee el catálogo del archivo (`leer_catalogo`), busca o crea las clasificaciones (`_clasificacion`), un solo producto con unidades por cargar, sin productos dados de baja. |
| `apps/descuentos/management/commands/poblar_descuentos.py` | 15 descuentos por plazo y 15 por expiración (`CANTIDAD_POR_EXPIRACION`); sin el producto dado de baja. |
| `apps/roles/management/commands/poblar_roles.py` (nuevo, con sus `__init__.py`) | Los tres roles de ejemplo. |
| Pruebas | `apps/descuentos/tests/test_comandos.py` (CP-532 a CP-536), `apps/roles/tests/test_comandos.py` (nuevo, CP-1376) y la cantidad de artículos en CP-549 y CP-1321. |
| Documentos | D-757 a D-759, CP-532 a CP-534, CP-1321 y CP-1376. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en el proyecto | **2799 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Mutación | 16 de 16 (ver la mutación 4 general). |
| Ensayo | La limpieza y la carga se ensayaron dos veces sobre una copia de la base real (`ensayo_limpieza`) antes de hacerlas en la base real. |

## 4. La base real

- **Respaldo antes de limpiar:** `respaldos/gamagestion_antes_de_limpiar_20261113.dump`.
- **Se borró:** los clientes y sus enlaces de reserva, las ventas, las reservas y las órdenes de pago, los descuentos, los productos (con sus lotes y su historial), las categorías, marcas, modelos y tamaños, los otros usuarios, los registros, las sesiones y los roles que no son del sistema.
- **Quedó:** el usuario gerente (admingama64@gmail.com), los roles Gerente y Empleado, los 32 permisos y la fórmula de cálculo.
- **Se cargó:** 1000 empaquetados y 492 fraccionados (16 categorías, 105 marcas, 190 modelos, 202 tamaños; 96 sin stock, 199 con stock bajo y 705 con stock ideal), 595 lotes (solo ADH0001 con unidades por cargar), 30 descuentos (por plazo: 13 activos y 2 inactivos; por expiración: 8 activos y 7 inactivos) y los roles Cajero, Repositor y Encargado de descuentos.
- **Respaldo de los archivos originales:** `scratchpad/respaldo_poblar_codigo` y `scratchpad/respaldo_poblar_docs`.
