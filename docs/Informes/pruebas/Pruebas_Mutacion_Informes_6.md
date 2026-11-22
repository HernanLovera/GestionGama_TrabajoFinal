# Pruebas — Mutación 6 — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Alcance** | La pantalla de informes (D-1106 a D-1113) |
| **Pruebas** | Para cada mutante: `apps/informes/tests/test_vistas_informes.py` (CP-2018 a CP-2025) |
| **Ejecución anterior** | [Pruebas_Mutacion_Informes_5.md](Pruebas_Mutacion_Informes_5.md) |
| **Implementación** | [IMPL-192](../implementaciones/IMPL-192_pantalla_de_informes.md) |
| **Método** | 43 mutantes sobre las vistas (`apps/informes/views/informes.py`), el formulario de los filtros (`apps/informes/forms.py`), la propiedad `nombre_del_periodo` (`apps/informes/models.py`), las plantillas de la pantalla, la tabla y la ventana del informe, y la entrada del menú (`templates/partials/sidebar.html`), en una copia del proyecto igual a él (con su propia base de pruebas, reusada entre corridas): cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**40 de 43 detectados** (en la primera corrida, 38: V12 y V13 sobrevivieron y se agregaron los controles que los detectan, respuestas 825.2 y 825.3). V09 queda como equivalente; F02 y T05, sin prueba (respuesta 825).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| V01 | la pantalla sin el control del gerente | Detectado (CP-2018) |
| V02 | la ventana sin el control del gerente | Detectado (CP-2018) |
| V03 | el PDF y la descarga sin el control del gerente | Detectado (CP-2018) |
| V04 | la búsqueda distingue mayúsculas | Detectado (CP-2025) |
| V05 | sin la búsqueda | Detectado (CP-2020, CP-2025) |
| V06 | la fecha desde ese día en adelante | Detectado (CP-2024, CP-2025) |
| V07 | sin el filtro por fecha | Detectado (CP-2024, CP-2025) |
| V08 | del más viejo al más reciente | Detectado (CP-2019, CP-2020, CP-2024, CP-2025) |
| V09 | ordenado solo por el número interno | Sobrevivió: equivalente (respuesta 825.1) |
| V10 | 16 por página | Detectado (CP-2020) |
| V11 | el total es el de la página | Detectado (CP-2020) |
| V12 | HTMX recibe la pantalla entera | Detectado (CP-2024), con el control agregado (respuesta 825.2) |
| V13 | los enlaces de las páginas sin la fecha | Detectado (CP-2020), con el paso agregado (respuesta 825.3) |
| V14 | la ventana siempre con archivo | Detectado (CP-2023) |
| V15 | el archivo que no está, sin el aviso | Detectado (CP-2023) |
| V16 | el archivo que no está vuelve a otra pantalla | Detectado (CP-2023) |
| V17 | el PDF se entrega como descarga | Detectado (CP-2021) |
| V18 | la descarga se entrega para mostrar | Detectado (CP-2022) |
| V19 | la descarga con otro nombre | Detectado (CP-2022) |
| V20 | el PDF con otro tipo | Detectado (CP-2021, CP-2022) |
| V21 | el PDF no se puede mostrar dentro de la página | Detectado (CP-2021) |
| V22 | la descarga también se puede mostrar dentro de una página | Detectado (CP-2022) |
| F01 | la fecha en otro formato | Detectado (CP-2020, CP-2024, CP-2025) |
| F02 | los filtros sin los valores por omisión | Sobrevivió: sin prueba (respuesta 825.4) |
| M01 | el período de un mes como de varios | Detectado (CP-2019) |
| M02 | el fin del período con el mes del comienzo | Detectado (CP-2019) |
| T01 | el tipo invertido | Detectado (CP-2019) |
| T02 | la hora sin el cero | Detectado (CP-2019) |
| T03 | siempre generado por el sistema | Detectado (CP-2019) |
| T04 | sin resultados solo con la fecha | Detectado (CP-2020) |
| T05 | sin resultados solo con la búsqueda | Sobrevivió: sin prueba (respuesta 825.5) |
| T06 | Ver abre la descarga | Detectado (CP-2019) |
| W01 | el visor con la descarga | Detectado (CP-2021) |
| W02 | sin el texto para el navegador que no muestra el PDF | Detectado (CP-2021) |
| W03 | sin el aviso de la descarga | Detectado (CP-2021) |
| W04 | el visor aunque no esté el archivo | Detectado (CP-2023) |
| W05 | Descargar aunque no esté el archivo | Detectado (CP-2023) |
| W06 | el archivo que no está, sin el aviso en la ventana | Detectado (CP-2023) |
| P01 | la búsqueda con otro texto de ayuda | Detectado (CP-2025) |
| P02 | la búsqueda no conserva el texto | Detectado (CP-2025) |
| P03 | la fecha no se conserva | Detectado (CP-2025) |
| P04 | sin los mensajes de la pantalla | Detectado (CP-2023) |
| S01 | el menú sin la dirección de informes | Detectado (CP-2018) |

## 2. Observaciones

- **V09:** ordenar solo por el número interno da el mismo orden que por la fecha de creación, porque los informes se numeran en el orden en que se generan y nunca se cargan con fecha atrasada. El autor lo registró como equivalente (respuesta 825.1).
- **V12 y V13** (respuestas 825.2 y 825.3): se agregó a CP-2024 que la respuesta del filtro con HTMX trae la tabla y el contador, sin el menú lateral; y a CP-2020, con los 16 informes creados el 01/11/2026, que el enlace a la página 2 con el filtro de fecha la conserve. Los cambios se agregaron al documento y a las pruebas, aprobados por el autor (respuesta 826).
- **F02:** sin los valores por omisión, una fecha inválida escrita a mano en la dirección daría un error del servidor. El autor decidió dejarlo sin prueba (respuesta 825.4).
- **T05:** con solo la fecha y sin coincidencias, la tabla diría "Todavía no hay informes." en lugar de "No se encontraron informes.". El autor decidió dejarlo sin prueba (respuesta 825.5).
