# Pruebas — Fase verde 37 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de inventario: el pedido del descuento por expiración en el alta (DEP-07a, D-216 a D-218) |
| **Pruebas** | Todas las del proyecto; detalle de CP-100 a CP-102 y CP-111 |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_36.md](Pruebas_FRoja_Inventario_36.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (IMPL-061): `ProductoEmpaquetado.crear()` ya no avisa a descuentos; la vista `aplicar_agregar`, después de registrar un expirable, pide a descuentos la ventana del alta del descuento (`solicitar_descuento_expiracion(usuario, paquete)`) y lleva a ella, recarga si no hay ventana, y avisa sin deshacer el alta si descuentos falla; el contrato de DEP-07a en `apps/descuentos/servicios.py` recibe el usuario y devuelve la dirección. |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **1005** |
| Pasaron (`.`) | **996** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **9** |

Hay dos casos más que en la fase verde 9 de descuentos (994 pasan): CP-100 a CP-102 tenían 4 casos en el modelo y ahora tienen 6 en la pantalla del alta.

## 2. Casos del pedido del descuento

| CP | Caso | Resultado |
|---|---|---|
| CP-100 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento[empaquetado]` | PASÓ |
| CP-100 | `test_confirmar_un_expirable_abre_la_ventana_del_descuento[fraccionable]` | PASÓ |
| CP-101 | `test_cuando_no_se_pide_el_descuento[alta_fallida]` | PASÓ |
| CP-101 | `test_cuando_no_se_pide_el_descuento[no_expirable]` | PASÓ |
| CP-101 | `test_cuando_no_se_pide_el_descuento[sin_permiso]` | PASÓ |
| CP-102 | `test_falla_del_modulo_de_descuentos_despues_del_alta` | PASÓ |
| CP-111 | `test_alta_de_un_expirable_con_el_modulo_real` | OMITIDA |

**Interpretación.** Pasan los casos que fallaban en la fase roja 36 y también las 160 pruebas existentes que fallaban al crear un producto expirable. CP-111 sigue omitida hasta el paso 9 de descuentos.
