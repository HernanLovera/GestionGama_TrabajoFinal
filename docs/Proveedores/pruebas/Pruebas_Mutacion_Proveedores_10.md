# Pruebas — Mutación 10 — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Alcance** | El paso 12: el gráfico de precios y aplicar el precio de compra (D-870 a D-881): el método de inventario, la migración de roles, los formularios, las vistas y las plantillas |
| **Pruebas** | `test_vistas_grafico.py`; de `apps/inventario/tests/test_models.py`, `TestAplicarPrecioDeCompra`; de `apps/roles/tests/test_models.py`, la migración (CP-1553) y los permisos del sistema (CP-1032) |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_11.md](Pruebas_FVerde_Proveedores_11.md) |
| **Método** | 50 mutantes, en una copia del proyecto. Cada uno se aplica, se corren esas pruebas (solo las clases del paso de inventario y de roles, por el tiempo) y se restaura. Después de la primera corrida se agregaron los pasos de D-881, aprobados por el autor, y se volvieron a correr los sobrevivientes. |

---

## 1. Resultado

**Primera corrida: 48 de 50 detectados.** Sobrevivieron 2: G17, G31.

**Con los pasos de D-881: 50 de 50 detectados.** Todos los casos del paso (CP-1548 a CP-1578) tienen al menos un mutante propio que los hace fallar.

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| G01 | Se aplica a un producto dado de baja | `models.py` | CP-1551 |
| G02 | No se aplica el precio | `models.py` | CP-1548, CP-1549, CP-1550, CP-1572, CP-1573, CP-1574 |
| G03 | El nombre del paquete no cambia | `models.py` | CP-1550, CP-1573 |
| G04 | El nombre del fraccionado no cambia | `models.py` | CP-1550, CP-1552, CP-1573 |
| G05 | Otro nombre para el fraccionado | `models.py` | CP-1550, CP-1573 |
| G06 | La migración no cambia la descripción | `0007_descripcion_de_ver_proveedores.py` | CP-1032, CP-1553 |
| G07 | Deshacer la migración no vuelve a la anterior | `0007_descripcion_de_ver_proveedores.py` | CP-1553 |
| G08 | El criterio se ignora | `grafico.py` | CP-1557 |
| G09 | Las recomendaciones incluyen los dados de baja | `grafico.py` | CP-1556 |
| G10 | Once recomendaciones | `grafico.py` | CP-1558 |
| G11 | Las recomendaciones distinguen mayúsculas | `grafico.py` | CP-1556, CP-1557, CP-1558, CP-1560 |
| G12 | El gráfico de un producto dado de baja | `forms.py` | CP-1566 |
| G13 | Una oferta de otro producto sirve | `forms.py` | CP-1571 |
| G14 | Una oferta de un proveedor dado de baja sirve | `forms.py` | CP-1571, CP-1575 |
| G15 | Una oferta a 0 sirve | `forms.py` | CP-1571 |
| G16 | No se compara el precio confirmado | `forms.py` | CP-1575 |
| G17 | No se controla el producto dado de baja en el formulario | `forms.py` | CP-1576 (con los pasos de D-881) |
| G18 | Sin el aviso del nombre vacío | `forms.py` | CP-1570, CP-1574 |
| G19 | Sin el aviso del nombre igual | `forms.py` | CP-1570 |
| G20 | El aviso de largo desde los 91 caracteres | `forms.py` | CP-1570, CP-1574 |
| G21 | La casilla marcada siempre aplica el nombre | `forms.py` | CP-1574 |
| G22 | La casilla se ignora | `forms.py` | CP-1573 |
| G23 | El gráfico incluye los proveedores dados de baja | `grafico.py` | CP-1561, CP-1562, CP-1564, CP-1567 |
| G24 | El gráfico incluye las ofertas a 0 | `grafico.py` | CP-1561, CP-1562, CP-1564, CP-1567 |
| G25 | Las filas por precio | `grafico.py` | CP-1561 |
| G26 | La barra respecto del precio más bajo | `grafico.py` | CP-1561 |
| G27 | La mejor oferta es la más cara | `grafico.py` | CP-1561, CP-1564 |
| G28 | En un empate, la última por nombre | `grafico.py` | CP-1564 |
| G29 | El botón aparece sin el permiso | `grafico.py` | CP-1567 |
| G30 | Aplicar sin el permiso de modificar productos | `grafico.py` | CP-1567 |
| G31 | Aplicar sin el permiso de ver los proveedores | `grafico.py` | CP-1555 (con los pasos de D-881) |
| G32 | La pestaña sin el permiso | `grafico.py` | CP-1555 |
| G33 | Las recomendaciones sin el permiso | `grafico.py` | CP-1555 |
| G34 | El precio de venta nuevo con el precio actual | `grafico.py` | CP-1568, CP-1569 |
| G35 | Sin el precio del fraccionado | `grafico.py` | CP-1569 |
| G36 | El anuncio sin el proveedor | `grafico.py` | CP-1572, CP-1573 |
| G37 | El anuncio sin el nombre nuevo | `grafico.py` | CP-1573 |
| G38 | Un rechazo del inventario recarga | `grafico.py` | CP-1577 |
| G39 | Otro mensaje de falla | `grafico.py` | CP-1578 |
| G40 | Otro mensaje de éxito | `grafico.py` | CP-1572 |
| G41 | El mensaje con el nombre nuevo | `grafico.py` | CP-1573 |
| G42 | El precio aplicado no es el del catálogo | `grafico.py` | CP-1572, CP-1573, CP-1574 |
| G43 | Sin la única oferta | `_grafico.html` | CP-1563 |
| G44 | El botón cambia la dirección | `_grafico.html` | CP-1567 |
| G45 | La pestaña del gráfico no se marca | `_pestanas.html` | CP-1554 |
| G46 | El precio confirmado con coma | `_modal_aplicar_precio.html` | CP-1568 |
| G47 | La casilla marcada de entrada | `_modal_aplicar_precio.html` | CP-1568 |
| G48 | Sin el mensaje de ninguna coincidencia | `_sugerencias.html` | CP-1559 |
| G49 | La recomendación no pide su gráfico | `_sugerencias.html` | CP-1556 |
| G50 | Sin el aviso de ninguna oferta | `_grafico.html` | CP-1565 |

## 2. Observaciones

- **G17** (el formulario no controla el producto dado de baja): al aceptar, el inventario igual lo rechaza, con un mensaje que contiene el que espera la prueba. En la confirmación lo controla solo el formulario: CP-1576 paso 2.
- **G31** (confirmar y aplicar sin el permiso de ver los proveedores): ninguna prueba usaba esos botones con un rol sin ese permiso. CP-1555 paso 4.
- **G06 y G07** se aplicaron en una copia de la migración `roles.0007`; el proyecto no se toca.
- El código no cambió: solo se agregaron las pruebas.
