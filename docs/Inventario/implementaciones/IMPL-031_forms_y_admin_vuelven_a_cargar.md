# IMPL-031: `forms.py` y `admin.py` vuelven a cargar (paso 0 de la adaptación de pantallas)

| | |
|---|---|
| **Fecha** | 15/10/2026 |
| **Módulo** | Gestión de inventario (formularios y admin) |
| **Tipo de cambio** | Renombres de campos para que el proyecto vuelva a cargar. **Sin cambios de comportamiento.** |
| **Aprobado por** | Autor del proyecto (15/10/2026) |
| **Archivos** | `apps/inventario/forms.py`, `apps/inventario/admin.py` |

---

## 1. Problema

Desde IMPL-002, el modelo usa los nombres del MR (`cod_producto`, `cant_stock`, `baja`, `producto_origen`), pero los formularios y el admin seguían usando los viejos (`codigo`, `cantidad_stock`, `activo`, `paquete_origen`). Por eso:

- **`forms.py` no se podía importar:** `FieldError: Unknown field(s) (cantidad_stock)`. Como las vistas importan los formularios y las URL importan las vistas, no cargaba ninguna pantalla del sistema.
- **El admin no pasaba la verificación:** con los formularios corregidos, `manage.py check` todavía marcaba 10 errores en `admin.py`, y con errores de verificación `runserver` no arranca.

Es el **paso 0** del orden acordado para adaptar las pantallas: destrabar la aplicación antes de trabajar cada caso de uso.

## 2. Qué se hizo

Solo se renombraron campos, sin cambios de lógica.

| Archivo | Renombres |
|---|---|
| `forms.py` | `cantidad_stock` → `cant_stock` en `ProductoEmpaquetadoForm`, `ProductoFraccionadoForm`, `ProductoEmpaquetadoAltaForm` y `FraccionarForm` (incluido `clean_cantidad_stock` → `clean_cant_stock`). `codigo` → `cod_producto` en `ProductoEmpaquetadoAltaForm` (`fields`, `OBLIGATORIOS`, `error_messages`, `clean_codigo` → `clean_cod_producto`, `clean()`) y en las consultas de `codigo_en_uso()`. |
| `admin.py` | `codigo` → `cod_producto`, `cantidad_stock` → `cant_stock`, `activo` → `baja` y `paquete_origen` → `producto_origen`, en las columnas, filtros, búsquedas y grupos de campos de los dos productos. |

**Quedó fuera de este paso** porque no impide la carga; se resuelve en el paso de cada caso de uso:
- todo lo que los formularios repiten del modelo o contradicen de la documentación (detallado al autor el 15/10/2026);
- en el admin, `recalcular_todos_los_precios()` (eliminado en IMPL-018) y el comentario sobre `sincronizar_con_paquete()` (IMPL-019). La decisión de fondo sobre el admin queda para su propio paso.

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | **Sin problemas** (antes: `FieldError` al importar `forms.py`). |
| Carga de formularios, vistas y URL | Correcta. |
| `pytest --create-db` | **292 pasan, 0 fallan, 12 omitidas** (sin cambios). |
| `ruff check` (`forms.py`, `admin.py`) | Sin observaciones. |

Se probó primero en una copia del proyecto, para confirmar que no aparecían otros errores detrás de los de `forms.py`.

## 4. Decisiones del autor sobre los formularios (15/10/2026)

Se aplican al adaptar el alta (CU-01, CU-04) y el fraccionamiento (CU-25):

| Tema | Decisión |
|---|---|
| "Un paquete fraccionable debe contener más de una unidad" (lo controla hoy `ProductoEmpaquetadoAltaForm`) | **No se controla.** Se quita del formulario al adaptar el alta. |
| Códigos en mayúsculas | **Se convierten a mayúsculas** (por ejemplo, `tor001` → `TOR001`). Falta definir dónde va la conversión (formulario o modelo) al planificar el alta. |
| `stock_restante` de `FraccionarForm` | **Se mantiene** como dato para el usuario. |

## 5. Problemas encontrados

Ninguno.

## 6. Próximo paso

Paso 1, clasificaciones (CU-07 a CU-14). Antes de escribir sus pruebas, quedan por responder las preguntas planteadas al autor:
- la disposición de las pantallas (si se mantienen los modales);
- qué significa "notifica la operación";
- la baja de categoría por nombre o por id;
- los textos de los errores del DSD;
- elegir como padre una categoría dada de baja;
- los roles.
