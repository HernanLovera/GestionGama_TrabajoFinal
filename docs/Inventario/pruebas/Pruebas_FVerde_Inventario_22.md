# Pruebas — Fase verde 22 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 2, lista del inventario. Pruebas que cubren las reglas que la verificación por mutación 4 mostró sin cubrir |
| **Pruebas** | Todas las del proyecto; detalle de los casos nuevos o ajustados (CP-157, CP-171 y CP-174 a CP-176) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_21.md](Pruebas_FRoja_Inventario_21.md) (fase roja de estas pruebas) |
| **Cambio previo a esta ejecución** | Implementación de D-101 para la marca, el modelo y el tamaño (IMPL-034), aprobada por el autor: en `aplicar_filtros`, un id de una marca, modelo o tamaño dado de baja se ignora, como "Todas". |
| **Comando** | `pytest --create-db` (todas las pruebas del proyecto) |
| **Entorno** | Python 3.13.15, Django 6.0.8, pytest 9.1.1, pytest-django 4.13.0, PostgreSQL |

---

## 1. Resumen

| Dato | Todo el proyecto | Casos nuevos o ajustados |
|---|---|---|
| Casos ejecutados | **456** | **12** |
| Pasaron (`.`) | **444** | **12** |
| Fallaron (`F`) | **0** | **0** |
| Con error en la preparación (`E`) | **0** | **0** |
| Omitidas (`s`) | **12** | — |
| Código de salida de pytest | **0** (`OK`: todas las pruebas ejecutadas pasaron) | |

**Interpretación.** Se completó el ciclo rojo → verde de estas pruebas. Respecto de la fase roja 21:

- **Pasan los 12 casos**: los 3 de CP-175 que fallaban en el proyecto (marca, modelo y tamaño dados de baja) y los 9 que fallaban solo en el estado inicial de la copia.
- **Los demás casos no cambiaron:** siguen pasando y se omiten las 12 integraciones con módulos todavía no implementados.

---

## 2. Tipos de error

No hubo pruebas con error.

---

## 3. Resultado por prueba (casos nuevos o ajustados)

| CP | Título | Prueba (y datos del caso) | Código | Resultado |
|---|---|---|---|---|
| CP-157 | Datos de cada producto | `test_datos_de_cada_producto` | `.` | PASÓ |
| CP-171 | Los filtros ofrecen solo opciones activas | `test_opciones_de_los_filtros_solo_activas` | `.` | PASÓ |
| CP-174 | Una subcategoría que no corresponde se descarta | `test_subcategoria_que_no_corresponde_se_descarta[filtros0-esperados0]` | `.` | PASÓ |
| CP-174 | Una subcategoría que no corresponde se descarta | `test_subcategoria_que_no_corresponde_se_descarta[filtros1-esperados1]` | `.` | PASÓ |
| CP-174 | Una subcategoría que no corresponde se descarta | `test_subcategoria_que_no_corresponde_se_descarta[filtros2-esperados2]` | `.` | PASÓ |
| CP-175 | Una clasificación dada de baja no filtra | `test_clasificacion_dada_de_baja_no_filtra[filtros0-esperados0]` | `.` | PASÓ |
| CP-175 | Una clasificación dada de baja no filtra | `test_clasificacion_dada_de_baja_no_filtra[filtros1-esperados1]` | `.` | PASÓ |
| CP-175 | Una clasificación dada de baja no filtra | `test_clasificacion_dada_de_baja_no_filtra[filtros2-esperados2]` | `.` | PASÓ |
| CP-175 | Una clasificación dada de baja no filtra | `test_clasificacion_dada_de_baja_no_filtra[filtros3-esperados3]` | `.` | PASÓ |
| CP-175 | Una clasificación dada de baja no filtra | `test_clasificacion_dada_de_baja_no_filtra[filtros4-esperados4]` | `.` | PASÓ |
| CP-176 | Al filtrar se reemplazan los desplegables y el contador | `test_al_filtrar_se_reemplazan_los_desplegables_y_el_contador[filtros0-4 productos]` | `.` | PASÓ |
| CP-176 | Al filtrar se reemplazan los desplegables y el contador | `test_al_filtrar_se_reemplazan_los_desplegables_y_el_contador[filtros1-1 producto]` | `.` | PASÓ |

---

## 4. Próximo paso

Repetir la verificación por mutación del paso 2 (`Pruebas_Mutacion_Inventario_5.md`) y actualizar los comentarios antiguos, con el acuerdo del autor.
