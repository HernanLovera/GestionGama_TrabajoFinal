# Pruebas — Limpieza 1 — Clientes

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de clientes: limpieza de los casos de prueba (D-919, D-920) |
| **Documentos de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md), [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) |
| **Motivo** | Pedido del autor (respuestas 258 a 262, 17/11/2026), con los criterios de los módulos anteriores: se quitan los casos que otro ya cubre, los repetidos o muy similares (si al sacar uno y agregar un paso al que queda no se pierde nada) y los insignificantes. |
| **Cambios en el proyecto** | Solo pruebas y documentos; el código del sistema no cambia (no hay IMPL). Antes de aplicarlo, el autor aprobó el diff de la copia. |

---

## 1. Casos que se quitan, con su prueba

| Caso | Por qué | Lo cubre ahora |
|---|---|---|
| CP-861 | Las consultas no se anuncian: no es suficientemente significativo | — |

Con él sale la fixture `anuncios` de `test_vistas_clientes.py`, que solo usaba ese caso.

## 2. Casos que pasan a ser pasos de otro

| Caso que sale | Pasa a | Qué agrega al que queda |
|---|---|---|
| CP-826 | CP-825 | Los espacios de los extremos en el alta |
| CP-840 | CP-839 | Los espacios de los extremos en la modificación |
| CP-842 | CP-837 | El correo y el teléfono de otro cliente, al modificar |
| CP-868 | CP-867 | Los datos que viajan ocultos son los validados |
| CP-856 | CP-855 | El total en singular |
| CP-850 | CP-863 | La pantalla de clientes sin sesión |
| CP-1345 | CP-865 | Sin el permiso de reactivar |
| CP-1341 | CP-864 | El botón Reactivar (con su estilo, respuesta 261) |

Las pruebas de los casos que pasan a ser pasos se quedan donde estaban; su docstring nombra ahora el caso y los pasos que cubren. Los números de los casos que salen no se vuelven a usar. Quedan separados, por decisión del autor, los pares de datos válidos e inválidos, la misma situación en operaciones distintas, la base frente a la validación y los distintos momentos de la reserva.

## 3. Ejecución

En el proyecto, los tres archivos de pruebas que cambian (`test_models.py`, `test_vistas_abm.py` y `test_vistas_clientes.py`, en `apps/clientes/tests/`):

**151 pasan, 0 fallan.** Los hooks de pre-commit pasan sobre los tres archivos.
