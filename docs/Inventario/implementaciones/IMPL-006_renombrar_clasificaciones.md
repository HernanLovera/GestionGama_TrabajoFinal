# IMPL-006 — Renombrar las clases de clasificación según el modelo relacional

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Modelo de datos (renombre de clases) y migración |
| **Aprobado por** | Autor del proyecto (09/10/2026) |
| **Motivo** | Las pruebas de la fase roja no se podían recolectar porque importan `Categoria`, `Marca`, `Modelo` y `Tamano`, nombres del MR que el código no usaba ([Pruebas_FRoja_Inventario_1](../pruebas/Pruebas_FRoja_Inventario_1.md)) |

---

## 1. Qué se hizo

### 1.1 Renombre de clases

| Antes | Después | Origen |
|---|---|---|
| `CategoriaProducto` | `Categoria` | MR, tabla `Categoria` |
| `MarcaProducto` | `Marca` | MR, tabla `Marca` |
| `ModeloProducto` | `Modelo` | MR, tabla `Modelo` |
| `TamanoProducto` | `Tamano` | MR, tabla `Tamano` |

### 1.2 Archivos modificados

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | Definición de las cuatro clases y referencias desde `Producto`. |
| `apps/inventario/migrations/0003_renombrar_clasificaciones.py` (nuevo) | `RenameModel` de las cuatro clases (las tablas pasan a `inventario_categoria`, `inventario_marca`, `inventario_modelo` e `inventario_tamano`). |
| `apps/inventario/admin.py`, `forms.py`, `views/clasificaciones.py`, `views/inventario.py`, `management/commands/poblar_inventario.py` | Reemplazo mecánico de los nombres de clase, sin cambios de lógica. Hizo falta porque Django carga `admin.py` al arrancar: con el nombre viejo no funcionaban ni `migrate` ni pytest. |

Los nombres de las clases del admin (`CategoriaProductoAdmin`, etc.) no se cambiaron: son clases de configuración del admin, no del modelo.

### 1.3 Archivo renombrado

`docs/pruebas/Pruebas_FRoja_Invetario_1.md` → `Pruebas_FRoja_Inventario_1.md` (corrección del nombre pedida por el autor).

---

## 2. Verificación

| Comprobación | Resultado |
|---|---|
| `makemigrations inventario --check` | Sin cambios pendientes |
| `migrate inventario --skip-checks` | `0003_renombrar_clasificaciones` aplicada |
| `pytest --create-db` | Las pruebas se recolectan y ejecutan: 8 pasan, 61 fallan, 153 con error de preparación. Detalle en [Pruebas_FRoja_Inventario_2](../pruebas/Pruebas_FRoja_Inventario_2.md). |

---

## 3. Problemas encontrados

| # | Problema | Resolución |
|---|---|---|
| 1 | Al renombrar solo en `models.py`, Django no arrancaba: `admin.py` importa las clases al iniciar (`ImportError: cannot import name 'CategoriaProducto'`). | Se actualizaron los nombres en todos los módulos que usan las clases (reemplazo mecánico). |
| 2 | `migrate` requiere `--skip-checks` porque los formularios siguen usando nombres de campos anteriores (`cantidad_stock`), pendiente desde IMPL-002. | Sin cambios: se resolverá al adaptar formularios y vistas. |

---

## 4. Estado al finalizar

- Modelo: clases con los nombres del MR.
- Suite: fase roja con fallos propios (`AttributeError` por operaciones del dominio aún no implementadas).
- Siguiente paso: implementar las operaciones del dominio, previa aprobación del autor.
