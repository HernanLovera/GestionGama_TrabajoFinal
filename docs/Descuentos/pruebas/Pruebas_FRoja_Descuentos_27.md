# Pruebas — Fase roja 27 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: lo enviado se controla con formularios (corrección de las pautas) |
| **Pruebas** | Las clases nuevas `TestDatosControladosAltaPlazo` (`test_vistas_alta_plazo.py`: CP-810, CP-813, CP-815), `TestDatosControladosModificarPlazo` (`test_vistas_modificar_plazo.py`: CP-811, CP-814 paso 1) y `TestDatosControladosModificarExpiracion` (`test_vistas_modificar_expiracion.py`: CP-812, CP-814 paso 2) |
| **Documento de pruebas** | [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) (D-413 a D-417, sección 21) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_25.md](Pruebas_FVerde_Descuentos_25.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Ejecución

En el proyecto, con las tres clases nuevas:

| Resultado | Ejecuciones |
|---|---|
| Fallan | 13 |
| Pasan | 1 |

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| &quot;Cancelar&quot; con los datos validados (CP-810, CP-811 y CP-812, paso 1) | 3 | &quot;Cancelar&quot; devuelve lo enviado tal cual: la fecha &quot;1/1&quot;, el nombre con los espacios de los extremos. |
| &quot;Cancelar&quot; con datos alterados (CP-810, CP-811 y CP-812, paso 2) | 7 | &quot;Cancelar&quot; no valida: vuelve al formulario sin ningún error, aunque el porcentaje sea &quot;abc&quot; o 100, la fecha no exista, el nombre esté vacío o un producto no exista. |
| La confirmación lleva los datos validados (CP-813 y CP-814) | 3 | Los datos ocultos son los enviados (&quot;025&quot;, &quot;31/3&quot;, los productos repetidos y el dato &quot;baja&quot;), no los validados. |

Todas fallan por lo que falta implementar.

**Lo que ya pasa, y por qué está bien:** CP-815 (agregar un producto con la lista alterada). Hoy la vista ya descarta de la lista lo que no es un producto que existe y no repite los productos. El caso verifica que, al pasar ese control al formulario (D-415), se conserve.

Las demás pruebas de las pantallas de descuentos verifican lo que las pantallas ya hacen (D-413) y siguen pasando.
