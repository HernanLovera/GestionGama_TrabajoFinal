# IMPL-002 — Modelo de Inventario alineado al modelo relacional

| | |
|---|---|
| **Fecha** | 04/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Modelo de datos, migración y borrado de datos de desarrollo |
| **Aprobado por** | Autor del proyecto (04/10/2026) |
| **Pruebas** | [`docs/pruebas/PRUEBAS_inventario_modelos.md`](../pruebas/PRUEBAS_inventario_modelos.md) (PM-01 a PM-146) |
| **Antecedente** | [IMPL-001](IMPL-001_pruebas_modelos_inventario.md): pruebas escritas antes de implementar |

---

## 1. Respaldo y borrado de datos (D-25)

### 1.1 Respaldo

Antes de borrar se hizo un respaldo completo de la base de desarrollo:

| | |
|---|---|
| **Archivo** | `GamaGestion\respaldos\gamagestion_antes_IMPL-002_20261004_1906.dump` (fuera del repositorio) |
| **Formato** | `pg_dump -F c` (formato personalizado de PostgreSQL 18) |
| **Verificación** | `pg_restore -l` lista 29 tablas con datos, incluidas todas las de inventario y descuentos |
| **Restauración** | `pg_restore -h localhost -U <usuario> -d gamagestion --clean <archivo>` |

### 1.2 Borrado

Se ejecutó en una única transacción, con el código anterior al cambio. Si algo fallaba, no se borraba nada.

| Elemento | Registros borrados |
|---|---|
| Descuentos (7 por plazo, 0 por expiración) | 7 |
| Asignaciones producto–descuento por plazo | 31 |
| Lotes | 0 |
| Productos fraccionados | 20 |
| Productos empaquetados | 52 |
| Categorías | 7 |
| Marcas | 8 |
| Modelos | 25 |
| Tamaños | 45 |

**Se conservó** la fórmula de cálculo (IVA 21 %, ganancia 103 %), los usuarios y el resto de la base.

---

## 2. Cambios en el código

### 2.1 `apps/inventario/models.py`

| Elemento | Cambio | Fuente |
|---|---|---|
| `Producto` | `codigo` → `cod_producto` (solo letras y dígitos); `cantidad_stock` → `cant_stock`; `activo` → `baja`; `nombre` de 150 a 100 caracteres; `tamano` obligatorio; `precio_venta` decimal(10,2), nunca nulo, 0 por defecto | MR; D-01, D-05, D-07, D-10, D-21 |
| `Producto` | `EstadoStock` y `estado_stock` se mueven desde `ProductoEmpaquetado` | D-12 |
| `Producto` | `clean()`: el stock debe ser entero salvo que la subclase admita decimales (`admite_stock_decimal()`) | CU-01, CU-05; D-20 |
| `Producto` | `CHECK (cant_stock >= 0)` | D-23 |
| `ProductoEmpaquetado` | `precio_compra` decimal(10,2), 0 por defecto; un valor vacío se guarda como 0 | MR; D-01 |
| `ProductoEmpaquetado` | `cant_paquete` decimal(10,2), mayor a 0, entero si se mide por unidades | MR; CU-01 |
| `ProductoEmpaquetado` | `cant_reposicion` mayor o igual a 1 | CU-01 |
| `ProductoEmpaquetado` | Estado "Stock bajo" solo si el stock es **menor** al umbral (antes `<=`) | RF-03; D-11 |
| `ProductoEmpaquetado` | Con precio de compra 0, el precio de venta es 0 sin consultar la fórmula | D-19 |
| `ProductoEmpaquetado` | `CHECK` para `precio_compra >= 0`, `cant_paquete > 0` y `cant_reposicion >= 1` | D-23 |
| `ProductoFraccionado` | `paquete_origen` → `producto_origen` | MR |
| `ProductoFraccionado` | Estado de stock solo "Sin stock" o "Stock ideal"; stock decimal solo si se mide por peso | D-03, D-12, D-20 |
| ~~`Clasificacion` (nueva, abstracta)~~ | ~~Base común de categoría, marca, modelo y tamaño~~. **Eliminada en [IMPL-003](IMPL-003_quitar_clase_clasificacion.md)** a pedido del autor: cada clasificación define por sí misma `nombre` (30 caracteres), `baja` y `productos_asignados()` (solo productos activos). | MR; D-14 |
| Marca, Modelo, Tamaño | Nombre único entre activos sin distinguir mayúsculas (`UNIQUE` parcial) | D-16 |
| `CategoriaProducto` | `padre` (relación consigo misma), `nivel`, `subcategorias_activas()` y `clean()` (nombre distinto al del padre, máximo raíz + 2 niveles) | CU-07, CU-08; CO-10, CO-11; D-02, D-17 |
| `CategoriaProducto` | `UNIQUE` parcial para categorías raíz y para hermanas | D-02, D-16 |
| `FormulaCalculo` | IVA entre 1 y 99, ganancia al menos 1 (validadores y `CHECK`); el recálculo masivo omite productos con precio de compra 0 | CU-24; D-19, D-23 |
| Todos los modelos | `save()` ejecuta `full_clean()` antes de guardar | D-22 |

### 2.2 `apps/inventario/migrations/0002_alinear_modelo_relacional.py` (nueva)

Una sola migración, aplicada sobre tablas vacías (por eso no traspasa datos):

1. Renombres de campos: `codigo`, `cantidad_stock`, `paquete_origen`.
2. `activo` → `baja`.
3. `estado_stock` pasa de `ProductoEmpaquetado` a `Producto`.
4. Campos `baja` y `padre` en las clasificaciones.
5. Cambios de largo, precisión, valores por defecto y obligatoriedad.
6. Reemplazo de las restricciones de unicidad anteriores y creación de las nuevas `CHECK` y `UNIQUE` parciales.

Se aplicó con `manage.py migrate inventario --skip-checks`. Ver el problema 2 de la sección 4.

---

## 3. Resultado de las pruebas

Ejecución en el proyecto: `pytest --create-db`

| Resultado | Antes (IMPL-001) | Después |
|---|---|---|
| Aprobadas | 36 | **183** |
| Fallidas | 87 | 0 |
| Con error | 60 | 0 |

**Cobertura de `apps/inventario/models.py`: 98 %.** Las 6 líneas sin cubrir son:

| Línea | Contenido | Motivo |
|---|---|---|
| 83, 177, 446 | `__str__` de la fórmula, las clasificaciones y el producto | Solo de presentación; se cubrirán con las pruebas de vistas y admin |
| 119 | `calcular_precio_venta(None)` de la fórmula | Rama defensiva: desde el modelo nunca llega `None` (D-01) |
| 517 | `ValueError` en `asignar_tipo_producto()` | Rama defensiva: solo ocurriría si se guardara un `Producto` que no sea de ninguna subclase |
| 789 | `dividir_por_contenido()` con contenido 0 | Rama defensiva: `cant_paquete` debe ser mayor a 0 (validación y `CHECK`) |

---

## 4. Problemas y errores encontrados

| # | Problema | Resolución |
|---|---|---|
| 1 | `makemigrations` no detecta renombres en modo no interactivo: los interpreta como "borrar y crear" y no puede crear `cod_producto` sin valor por defecto. | La migración se escribió a mano, con `RenameField`, combinando los renombres con los cambios que sí detecta automáticamente. Se verificó que `makemigrations --check` no detecta cambios pendientes (PM-07). |
| 2 | `migrate` y `check` ejecutan las comprobaciones del sistema, que importan los formularios. Estos todavía usan `cantidad_stock` y fallan con `FieldError`. | La migración se aplicó con `--skip-checks`. Es esperado: los formularios se adaptan en la etapa siguiente. |
| 3 | En el prototipo, mover `estado_stock` a la clase padre producía un choque de nombres entre padre e hija. | En la migración definitiva primero se quita el campo de la hija y después se agrega en el padre. Es posible porque las tablas están vacías. |
| 4 | Al borrar productos, los 7 descuentos por plazo quedaban sin productos, en contradicción con CU-87. | Por decisión del autor también se borraron los descuentos. |

---

## 5. Estado del sistema al finalizar

| Parte | Estado |
|---|---|
| Modelos de inventario | Alineados al MR y a las decisiones D-01 a D-26; 183 pruebas aprobadas |
| Base de desarrollo | Inventario y descuentos vacíos; fórmula 21/103; resto sin cambios |
| `manage.py check` / servidor | **Falla**: formularios de inventario con nombres anteriores (`cantidad_stock`) |
| Formularios, vistas, plantillas, admin y comandos de carga de inventario | Pendientes de adaptar |
| App `descuentos` | Pendiente de adaptar: usa `activo`, `codigo` y `cantidad_stock` del producto |
| App `ventas` | Desactivada en `INSTALLED_APPS` (sin cambios) |

---

## 6. Próximos pasos

1. Adaptar formularios, vistas, plantillas, admin y comandos de carga de inventario, cada uno con sus pruebas escritas antes de implementar.
2. Volver a cargar datos de prueba que cumplan las reglas nuevas (códigos sin guion, categorías con jerarquía).
3. Adaptar la app `descuentos`.
4. Actualizar la documentación del TF según la sección 9 del documento de pruebas (a cargo del autor).
