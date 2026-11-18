# Pruebas — Fase verde 5 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el alta, la modificación y la baja con los correos (paso 3 del plan) |
| **Pruebas** | Todas las del proyecto; detalle de CP-863 a CP-889 |
| **Ejecución anterior** | [Pruebas_FRoja_Clientes_5.md](Pruebas_FRoja_Clientes_5.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (07/11/2026): los permisos `clientes.alta_cliente`, `clientes.modificar_cliente` y `clientes.baja_cliente`; las diez direcciones; `ClienteAltaForm` y `ClienteModificacionForm`; el método `controlar_estado` del modelo (un solo control del estado del cliente, que usan el modelo y las vistas, por indicación del autor); las vistas del alta, la modificación y la baja en `views/clientes.py`, junto con la lista (por indicación del autor), con sus funciones auxiliares; la ventana `partials/_modal_cliente.html`; la confirmación de inventario, reutilizada (por indicación del autor); el botón Agregar cliente, los mensajes y la columna de acciones de la lista. Sin migraciones. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2177** |
| Pasaron (`.`) | **2171** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

Antes de aplicarla, la implementación se verificó en una copia: `manage.py check` no informa problemas, `makemigrations --check` no detecta cambios pendientes, los hooks de pre-commit pasan y la suite completa pasa (2171). En la copia, dos corridas de la suite completa se cortaron por falta de memoria de la máquina (`MemoryError` de pytest, con todas las pruebas ejecutadas hasta ese momento pasando); por eso, desde esta fase la suite se corre en dos partes.

Cobertura: el formulario, el modelo y las vistas de clientes quedan cubiertos salvo las líneas defensivas: el modelo rechaza al guardar lo que el formulario ya validó (otro usuario registró el mismo DNI o dio de baja al cliente en el instante entre la validación y el guardado).

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-863 a CP-889 | 38 | PASARON |

**Interpretación.** Pasan las 38 pruebas que fallaban en la fase roja, con los ajustes aprobados por el autor (la confirmación con los botones Aceptar y Cancelar, y el paso 4 de CP-889). El resto del proyecto sigue pasando: antes eran 2133; se suman las 38 del alta, la modificación y la baja. Las 6 omitidas son las mismas de las ejecuciones anteriores.
