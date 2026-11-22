# Pruebas — Mutación 8 — Informes

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Alcance** | El admin de los informes (D-1123, D-1124) y la pantalla de carga de la ventana del período (D-1115) |
| **Pruebas** | Para cada mutante: `apps/informes/tests/test_admin.py` (CP-2035 a CP-2037) y `apps/informes/tests/test_a_pedido.py` (CP-2026 a CP-2034 y CP-2039) |
| **Ejecución anterior** | [Pruebas_Mutacion_Informes_7.md](Pruebas_Mutacion_Informes_7.md) |
| **Implementación** | [IMPL-194](../implementaciones/IMPL-194_admin_y_recorridos_de_informes.md) |
| **Método** | 13 mutantes sobre `apps/informes/admin.py` y la ventana del período, en una copia del proyecto igual a él (con su propia base de pruebas, reusada entre corridas): cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Los recorridos completos (CP-2038 a CP-2041) son pruebas de funciones ya verificadas en las mutaciones 5 a 7; no tienen mutantes propios. El estilo de los campos de la ventana del período es solo visual: no tiene prueba ni mutante. |

---

## 1. Resultado

**13 de 13 detectados.** En la primera corrida, 12: AD08 sobrevivió y se corrigió el control de CP-2037 (respuesta 867).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| AD01 | se puede agregar | Detectado (CP-2035) |
| AD02 | se puede modificar | Detectado (CP-2035, CP-2037) |
| AD03 | se puede borrar | Detectado (CP-2035, CP-2036) |
| AD04 | la lista sin el usuario | Detectado (CP-2036) |
| AD05 | la lista del más viejo al más reciente | Detectado (CP-2036) |
| AD06 | la búsqueda por el usuario | Detectado (CP-2036) |
| AD07 | sin el filtro por automático | Detectado (CP-2036) |
| AD08 | el archivo con el enlace de Django | Detectado (CP-2037), con el control corregido (respuesta 867) |
| AD09 | el detalle sin las ventas | Detectado (CP-2035, CP-2037) |
| AD10 | el detalle sin las reservas | Detectado (CP-2035, CP-2037) |
| AD11 | el detalle sin el comienzo del período | Detectado (CP-2037) |
| AD12 | la lista sin el comienzo del período | Detectado (CP-2036) |
| W01 | Aceptar sin la pantalla de carga | Detectado (CP-2026) |

## 2. Observaciones

- **AD08** (respuesta 867): con el campo `archivo` de Django, el detalle mostraría el enlace `/informes/INF-00000001.pdf` (el proyecto no define `MEDIA_URL`, a propósito: los archivos subidos no se publican), que no existe. CP-2037 buscaba `/media/` y no lo veía; ahora verifica que no haya ningún enlace al archivo. El cambio se aprobó en el documento y en la prueba (respuesta 868).
