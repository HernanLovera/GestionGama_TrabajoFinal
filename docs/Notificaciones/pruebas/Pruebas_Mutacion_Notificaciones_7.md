# Pruebas — Mutación 7 — Notificaciones

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Alcance** | El panel sin la pantalla de carga (D-1280). La línea de la ventana (D-1279) es solo de estilo, sin prueba automática. |
| **Pruebas** | Para cada mutante: `apps/notificaciones/tests/test_panel.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Notificaciones_6.md](Pruebas_Mutacion_Notificaciones_6.md) |
| **Implementación** | [IMPL-216](../implementaciones/IMPL-216_ventana_y_pantalla_de_carga_del_panel.md) |
| **Método** | 4 mutantes en una copia del proyecto igual a él, cada uno quita la marca `data-sin-carga` de un elemento del panel; se corren las pruebas del panel y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**4 de 4 detectados.**

| Mutante | Qué cambia | Resultado |
|---|---|---|
| S01 | la pestaña &quot;Todas&quot; muestra la pantalla de carga | Detectado (CP-2218) |
| S02 | la lista del panel muestra la pantalla de carga | Detectado (CP-2218) |
| S03 | &quot;Ver más&quot; muestra la pantalla de carga | Detectado (CP-2209) |
| S04 | abrir una notificación muestra la pantalla de carga | Detectado (CP-2211) |

## 2. Sobrevivientes

Ninguno.
