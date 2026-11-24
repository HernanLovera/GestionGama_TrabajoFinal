# Pruebas — Mutación 1 — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | El modelo del módulo (D-1239, D-1240, D-1242) |
| **Pruebas** | Para cada mutante: `apps/notificaciones/tests/test_models.py` (CP-2200 a CP-2204) |
| **Ejecución anterior** | — (primera del módulo) |
| **Implementación** | [IMPL-210](../implementaciones/IMPL-210_modelo_de_notificaciones.md) |
| **Método** | 16 mutantes en una copia del proyecto igual a él: 10 sobre el modelo (`apps/notificaciones/models.py`) y 6 sobre la migración (`notificaciones/0001_initial`: las restricciones de la base y la referencia al usuario). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. La base de prueba se crea de nuevo en cada corrida, porque los mutantes de la migración cambian la base. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**16 de 16 detectados.**

| Mutante | Qué cambia | Resultado |
|---|---|---|
| N01 | el mensaje puede quedar vacío (modelo) | Detectado (CP-2201) |
| N02 | la operación puede quedar vacía (modelo) | Detectado (CP-2201) |
| N03 | sin el control del nombre del sistema | Detectado (CP-2201) |
| N04 | otro nombre para el sistema (modelo) | Detectado (CP-2200) |
| N05 | borrar al usuario borra las notificaciones que causó | Detectado (CP-2204) |
| N06 | el canal Auditoría permitido (modelo) | Detectado (CP-2203) |
| N07 | la misma notificación dos veces por el mismo canal (modelo) | Detectado (CP-2203) |
| N08 | llega ya leída | Detectado (CP-2202, CP-2203, CP-2204) |
| N09 | borrar una notificación no borra sus destinatarios | Detectado (CP-2204) |
| N10 | borrar al usuario no borra sus copias | Detectado (CP-2204) |
| G01 | la base acepta el mensaje vacío | Detectado (CP-2201) |
| G02 | la base acepta la operación vacía | Detectado (CP-2201) |
| G03 | la base acepta una notificación sin usuario con otro nombre | Detectado (CP-2201) |
| G04 | la base acepta el canal Auditoría | Detectado (CP-2203) |
| G05 | la base acepta la misma notificación dos veces por el mismo canal | Detectado (CP-2203) |
| G06 | la base guarda la referencia al usuario con restricción | Detectado (CP-2204) |

## 2. Sobrevivientes

Ninguno.
