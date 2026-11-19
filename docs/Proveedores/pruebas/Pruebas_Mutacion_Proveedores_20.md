# Pruebas — Mutación 20 — Proveedores

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Alcance** | Paso 13, el admin del módulo y la limpieza del inventario (D-988 a D-990) |
| **Pruebas** | Para cada mutante: `test_admin.py` y `test_comandos.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_19.md](Pruebas_Mutacion_Proveedores_19.md) |
| **Implementación** | [IMPL-171](../implementaciones/IMPL-171_admin_de_proveedores.md) |
| **Método** | 24 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**Primera corrida: 20 de 24 detectados.** Sobrevivieron cuatro, y el autor decidió (respuestas 516 a 518, 19/11/2026):

- **C01**, equivalente: los inlines no necesitan sus propios permisos, porque lo que los contiene es de solo lectura. Se quitaron los permisos de los tres inlines (D-989).
- **C06 y C07**: CP-1831 tenía una sola consulta, así que buscar y filtrar siempre la devolvían. Se agregó la consulta CON-00000002, finalizada, y que la lista ofrezca el filtro por estado (Django acepta filtrar desde la dirección aunque no se muestre el filtro).
- **L04**: ningún caso probaba que, si la limpieza falla, los archivos sigan en el disco. Se agregó CP-1833 (D-990).

**Después de los cambios, C06, C07 y L04 se detectan: 23 de 23, más C01 quitado por equivalente.**

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| A01 | se puede agregar un proveedor | `admin.py` | Detectado (CP-1825) |
| A02 | se puede borrar un proveedor | `admin.py` | Detectado (CP-1825) |
| A03 | un proveedor dado de baja se modifica | `admin.py` | Detectado (CP-1826) |
| A04 | el correo se modifica | `admin.py` | Detectado (CP-1826, CP-1829) |
| A05 | guarda directo, sin la operación del modelo | `admin.py` | Detectado (CP-1829) |
| A06 | el mensaje del obligatorio es el de Django | `admin.py` | Detectado (CP-1826) |
| A07 | el rechazo de la baja se informa como información | `admin.py` | Detectado (CP-1827) |
| A08 | no busca por correo | `admin.py` | Detectado (CP-1828) |
| A09 | sin el filtro por la baja | `admin.py` | Detectado (CP-1828) |
| A10 | sin ordenar por nombre | `admin.py` | Detectado (CP-1828) |
| A11 | sin el teléfono en la lista | `admin.py` | Detectado (CP-1828) |
| C01 | las filas del catálogo se pueden cambiar | `admin.py` | Equivalente: con el catálogo de solo lectura, Django ya muestra sus filas de solo lectura. Se quitaron los permisos de los tres inlines (respuesta 516) |
| C02 | sin las filas del catálogo | `admin.py` | Detectado (CP-1830) |
| C03 | el catálogo se puede cambiar | `admin.py` | Detectado (CP-1825) |
| C04 | la consulta se puede cambiar | `admin.py` | Detectado (CP-1825) |
| C05 | sin las respuestas dentro de la consulta | `admin.py` | Detectado (CP-1831) |
| C06 | sin el filtro por estado de las consultas | `admin.py` | Detectado (CP-1831, con la segunda consulta y el filtro que ofrece la lista, respuesta 517) |
| C07 | sin la búsqueda por código de las consultas | `admin.py` | Detectado (CP-1831, con la segunda consulta, respuesta 517) |
| C08 | la respuesta muestra la huella del enlace | `admin.py` | Detectado (CP-1831) |
| C09 | sin los productos dentro de la respuesta | `admin.py` | Detectado (CP-1831) |
| L01 | no borra lo de proveedores | `poblar_inventario.py` | Detectado (CP-1832) |
| L02 | no borra los archivos del disco | `poblar_inventario.py` | Detectado (CP-1832) |
| L03 | el resumen no menciona los proveedores | `poblar_inventario.py` | Detectado (CP-1832) |
| L04 | borra los archivos en el momento, aunque la limpieza falle después | `poblar_inventario.py` | Detectado (CP-1833, agregado por esta mutación, respuesta 518) |
