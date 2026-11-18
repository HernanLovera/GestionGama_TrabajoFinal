# Pruebas — Fase roja 42 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de inventario: lo enviado se controla con formularios (corrección de las pautas) |
| **Pruebas** | Las clases nuevas `TestDatosControladosAlta` (`test_vistas_alta_producto.py`: CP-817, CP-822), `TestDatosControladosModificar` (`test_vistas_modificar_producto.py`: CP-818, CP-823 pasos 1 y 2), `TestDatosControladosUmbral` (`test_vistas_umbral.py`: CP-819, CP-823 paso 3), `TestDatosControladosFraccionar` (`test_vistas_fraccionar.py`: CP-820), `TestDatosControladosFormula` (`test_vistas_formula.py`: CP-821) y `TestFiltrosAlterados` (`test_vistas_inventario.py`: CP-824) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (D-418 a D-421, sección 23) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_42.md](Pruebas_FVerde_Inventario_42.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (07/11/2026). |

---

## 1. Ejecución

En el proyecto, con las seis clases nuevas:

| Resultado | Ejecuciones |
|---|---|
| Fallan | 27 |
| Pasan | 8 |

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| &quot;Cancelar&quot; con los datos validados (CP-817 a CP-821, paso 1; CP-818 paso 3, con espacios) | 6 | &quot;Cancelar&quot; devuelve lo enviado tal cual: el nombre con los espacios de los extremos, el código en minúsculas, &quot;040&quot;, &quot;020&quot;, &quot;025&quot;, &quot;02&quot;, &quot;010&quot; y &quot;040&quot;. |
| &quot;Cancelar&quot; con datos alterados (CP-817 a CP-821, paso 2; CP-818 paso 3, con el nombre vacío) | 12 | &quot;Cancelar&quot; no valida: vuelve al formulario sin ningún error, aunque el precio o el umbral sean &quot;abc&quot;, la marca no exista, el código tenga un guion, la cantidad supere los paquetes disponibles, la ganancia sea 0 o el nombre esté vacío. |
| La confirmación lleva los datos validados (CP-822 y CP-823) | 5 | Los datos ocultos son los enviados: el nombre con espacios, el código en minúsculas, los números con ceros de más y el código del fraccionado vacío. |
| Un filtro con un carácter nulo (CP-824, paso 4: la búsqueda, el tipo y el estado) | 3 | La lista da error (`ValueError`: la base no admite el carácter nulo), porque el valor se usa sin validar. |
| Los enlaces de las páginas (CP-824, paso 5) | 1 | El enlace a la página 2 lleva la marca &quot;abc&quot;, copiada de la dirección recibida. |

Todas fallan por lo que falta implementar.

**Lo que ya pasa, y por qué está bien:** los pasos 1 a 3 de CP-824 (tipo o estado desconocidos, campo de búsqueda desconocido, marca o categoría que no es un número) y, del paso 4, el carácter nulo en la marca, la categoría y el campo de búsqueda. Hoy la vista ya ignora una clasificación que no es un número y busca por nombre con un campo desconocido. Los casos verifican que, al pasar esos controles al formulario (D-419), se conserven.

Las demás pruebas de las pantallas de inventario verifican lo que las pantallas ya hacen (D-418) y siguen pasando. Black acepta las pruebas sin cambios.
