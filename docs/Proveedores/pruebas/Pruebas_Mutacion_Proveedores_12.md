# Pruebas — Mutación 12 — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Alcance** | Paso 7: la consulta de disponibilidad manual (D-885 a D-900) |
| **Pruebas** | `test_vistas_consultas.py`, `test_vistas_consulta_manual.py`, `test_tablas.py` (`TestConsulta`, `TestItemConsulta`) y `test_vistas_proveedores.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_13.md](Pruebas_FVerde_Proveedores_13.md) |
| **Método** | 45 mutantes, en una copia del proyecto. Cada uno se aplica, se corren esas pruebas y se restaura. |

---

## 1. Resultado

**45 de 45 detectados** (después de agregar CP-1622, D-900).

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| K01 | La base no acepta Errónea | `models.py` | CP-1418 |
| K02 | El modelo acepta más de 100.000 | `models.py` | CP-1428 |
| K03 | La base acepta más de 100.000 | `0005_consulta_erronea_y_cantidad_maxima.py` | CP-1428 |
| K04 | No vuelve a controlar los proveedores | `models.py` | CP-1612 |
| K05 | No vuelve a controlar los productos | `models.py` | CP-1612 |
| K06 | No bloquea los productos | `models.py` | CP-1612 |
| K07 | La consulta queda como automática | `models.py` | CP-1608, CP-1609, CP-1610, CP-1611, CP-1613, CP-1614, CP-1616, CP-1617, CP-1618, CP-1619, CP-1620 |
| K08 | No pide la tarea de los correos | `models.py` | CP-1613, CP-1614, CP-1616, CP-1617, CP-1618, CP-1619 |
| K09 | No guarda la huella del código enviado | `tasks.py` | CP-1613 |
| K10 | No marca la respuesta como enviada | `tasks.py` | CP-1613, CP-1616 |
| K11 | Una conexión por correo | `tasks.py` | CP-1614 |
| K12 | Si fallan todos, no pasa a errónea | `tasks.py` | CP-1617, CP-1618 |
| K13 | Si falla uno, pasa a errónea | `tasks.py` | CP-1616 |
| K14 | No avisa al gerente | `tasks.py` | CP-1616, CP-1617, CP-1618, CP-1619 |
| K15 | Otro asunto del correo al gerente | `tasks.py` | CP-1616 |
| K16 | El vencimiento sin la hora local | `tasks.py` | CP-1613 |
| K17 | Los productos del correo en otro orden | `tasks.py` | CP-1613 |
| K18 | Cuenta cualquier consulta, no solo las pendientes | `servicios.py` | CP-1620 |
| K19 | Nunca hay consultas pendientes | `servicios.py` | CP-1620 |
| K20 | Las cantidades sin máximo | `forms.py` | CP-1601 |
| K21 | Las cantidades sin mínimo | `forms.py` | CP-1601, CP-1603 |
| K22 | Los repetidos se cuentan dos veces | `forms.py` | CP-1622 |
| K23 | Los proveedores dados de baja se pueden elegir | `forms.py` | CP-1591, CP-1592, CP-1594, CP-1606 |
| K24 | Agregar no controla los repetidos | `forms.py` | CP-1598 |
| K25 | El producto agregado empieza en 0 | `forms.py` | CP-1597, CP-1607 |
| K26 | Más sugerencias | `consultas.py` | CP-1596 |
| K27 | Las sugerencias solo por nombre | `consultas.py` | CP-1596 |
| K28 | La búsqueda no restringe | `consultas.py` | CP-1583, CP-1584, CP-1585, CP-1586 |
| K29 | El estado no restringe | `consultas.py` | CP-1586 |
| K30 | De la más vieja a la más nueva | `consultas.py` | CP-1582, CP-1583, CP-1585, CP-1586, CP-1587 |
| K31 | Veinte por página | `consultas.py` | CP-1583, CP-1586 |
| K32 | Confirmar sin controlar el permiso | `consultas.py` | CP-1590 |
| K33 | Aplicar sin controlar el permiso | `consultas.py` | CP-1590 |
| K34 | El anuncio sin el código | `consultas.py` | CP-1608, CP-1609 |
| K35 | El aviso de agregar no va a la ventana | `consultas.py` | CP-1606 |
| K36 | Las sugerencias sin permiso no avisan | `consultas.py` | CP-1590 |
| K37 | El botón sin controlar el permiso | `proveedores.html` | CP-1589 |
| K38 | El botón cambia la dirección | `proveedores.html` | CP-1535, CP-1589 |
| K39 | La errónea muestra Ver | `_tabla_consultas.html` | CP-1582 |
| K40 | Sin el contador al buscar | `_tabla_consultas.html` | CP-1583, CP-1585 |
| K41 | La cantidad sin máximo en el campo | `_lista_productos_consulta.html` | CP-1597 |
| K42 | La confirmación sin las cantidades | `_modal_confirmar_consulta.html` | CP-1604 |
| K43 | Lo elegido no queda marcado | `_modal_proveedores_consulta.html` | CP-1594 |
| K44 | La pestaña de consultas no se marca | `_pestanas.html` | CP-1581 |
| K45 | Las sugerencias sin el texto buscado | `_sugerencias_consulta.html` | CP-1596 |

## 2. Observaciones

- **Primera ejecución.** CP-1608 paso 2 fallaba con todos los mutantes, y también sin mutantes cuando se volvió a correr: confirmaba la consulta con la hora congelada (10:30) y pedía la pantalla de consultas con la hora real, cuando la sesión ya había vencido por inactividad. Se corrigió la prueba (la pantalla se pide a la misma hora congelada; lo esperado no cambia) y se volvió a correr la mutación completa.
- **K03.** En las pruebas, la regla de la base la crea la migración, no el modelo: el mutante se aplica a `0005_consulta_erronea_y_cantidad_maxima.py` (en la primera ejecución, aplicado al modelo, no cambiaba nada que una prueba pudiera ver).
- **K22.** El producto repetido en lo enviado (solo con datos alterados) no lo cubría ninguna prueba: el autor aprobó CP-1622 (D-900); con ella, K22 se detecta.
- La copia mostró además, antes de aplicar la implementación, que CP-1619 desactivaba al gerente con un dato que no existe; se corrigió la preparación (`baja` y el estado Inactivo), sin cambiar lo esperado.
- El cierre de las sugerencias al hacer clic fuera, el contador del mensaje, quitar un producto y la lista de seleccionados son JavaScript: los verifica el autor en el navegador.
