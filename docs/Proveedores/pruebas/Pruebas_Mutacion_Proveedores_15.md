# Pruebas — Mutación 15 — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Alcance** | Paso 8, la respuesta del proveedor (D-954 a D-962): los controles del enlace y su orden, el registro de la respuesta, el control del precio, el formulario, las vistas de la página y sus plantillas |
| **Pruebas** | Para cada mutante, las pruebas del paso 8 (CP-1722 a CP-1750): `test_models.py` (sección 18) y `test_vistas_respuesta.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_14.md](Pruebas_Mutacion_Proveedores_14.md) |
| **Implementación** | [IMPL-166](../implementaciones/IMPL-166_respuesta_del_proveedor.md) |
| **Método** | 35 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren las pruebas del paso 8 y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**34 de 35 detectados.** P05 sobrevive: el autor decidió no agregar un caso (respuesta 430).

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| A01 | acepta el enlace de un correo que no salió | `models.py` | Detectado (CP-1723, CP-1732) |
| A02 | acepta el enlace de un proveedor dado de baja | `models.py` | Detectado (CP-1723, CP-1726) |
| A03 | acepta una respuesta ya respondida | `models.py` | Detectado (CP-1724, CP-1726, CP-1732, CP-1733, CP-1736, CP-1743, CP-1744, CP-1750) |
| A04 | a la hora justa del vencimiento ya no vale | `models.py` | Detectado (CP-1722) |
| A05 | no mira si la consulta sigue pendiente | `models.py` | Detectado (CP-1725) |
| A06 | no bloquea la respuesta al registrarla | `models.py` | Detectado (CP-1733) |
| R01 | un producto que falta cuenta como no disponible | `models.py` | Detectado (CP-1730) |
| R02 | el total del producto es el precio unitario | `models.py` | Detectado (CP-1727, CP-1728, CP-1729, CP-1731, CP-1732, CP-1733, CP-1743, CP-1744, CP-1749, CP-1750) |
| R03 | sin nada disponible, el total es 0 (no sin oferta) | `models.py` | Detectado (CP-1728) |
| R04 | la suma no tiene máximo | `models.py` | Detectado (CP-1731) |
| R05 | los errores de los productos no impiden guardar | `models.py` | Detectado (CP-1730, CP-1731) |
| P01 | un precio de 0 se acepta | `models.py` | Detectado (CP-1730, CP-1738, CP-1745) |
| P02 | se aceptan tres decimales | `models.py` | Detectado (CP-1730, CP-1738) |
| P03 | el precio máximo es diez veces mayor | `models.py` | Detectado (CP-1730, CP-1738) |
| P04 | el total del producto no tiene máximo | `models.py` | Detectado (CP-1731, CP-1739) |
| P05 | un precio que no es finito no se rechaza | `models.py` | Sobrevive: ningún caso manda un precio NaN o infinito. El control existe y funciona (la página y el modelo responden "El precio unitario debe ser un número."); el autor decidió no agregar el caso (respuesta 430) |
| F01 | el formulario no exige Sí o No | `forms.py` | Detectado (CP-1737, CP-1745) |
| F02 | otro mensaje para un precio que no es un número | `forms.py` | Detectado (CP-1738) |
| F03 | el formulario no controla la suma | `forms.py` | Detectado (CP-1739) |
| F04 | el formulario no controla el precio | `forms.py` | Detectado (CP-1738, CP-1739, CP-1745) |
| V01 | la confirmación no se abre como ventana | `views/respuesta.py` | Detectado (CP-1740, CP-1741, CP-1742, CP-1744, CP-1745, CP-1749, CP-1750) |
| V02 | el detalle cuenta mal los productos | `views/respuesta.py` | Detectado (CP-1740, CP-1741) |
| V03 | sin disponibles no lo dice | `views/respuesta.py` | Detectado (CP-1742) |
| V04 | la confirmación no reenvía los precios | `views/respuesta.py` | Detectado (CP-1741) |
| V05 | no anuncia la respuesta registrada | `views/respuesta.py` | Detectado (CP-1743, CP-1750) |
| V06 | no anuncia la falla | `views/respuesta.py` | Detectado (CP-1746) |
| V07 | el total de una fila sin precio es $ 0,00 | `views/respuesta.py` | Detectado (CP-1735) |
| V08 | con errores no conserva lo marcado | `views/respuesta.py` | Detectado (CP-1737) |
| V09 | el mensaje final sin el nombre del proveedor | `views/respuesta.py` | Detectado (CP-1743) |
| T01 | el precio no está bloqueado sin Sí | `_tabla_respuesta.html` | Detectado (CP-1735) |
| T02 | la fila sin la cantidad para el script | `_tabla_respuesta.html` | Detectado (CP-1735) |
| T03 | otro título de la pestaña | `responder.html` | Detectado (CP-1734) |
| T04 | el Sí aparece marcado al abrir | `_tabla_respuesta.html` | Detectado (CP-1735) |
| T05 | sin el total de la respuesta | `_tabla_respuesta.html` | Detectado (CP-1734) |
| A07 | el dado de baja se controla después de lo respondido | `models.py` | Detectado (CP-1726) |

## 2. El mutante que sobrevive

**P05** quita, del control del precio (`error_del_precio`), la línea que rechaza un precio que no es un número finito. Un texto como "NaN" o "Infinity" se lee como un número especial; con la línea, la página y el modelo informan "El precio unitario debe ser un número." (se verificó con la función del proyecto, también con "-Infinity" y "sNaN"); sin ella, el sistema fallaría con un error interno. El campo del navegador no deja escribir esos textos, pero se pueden mandar a mano. Ningún caso los manda, por eso el mutante sobrevive. El autor decidió no agregar el caso (respuesta 430): el control queda en el código.
