# Pruebas — Mutación 1 — Pedidos

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Alcance** | Paso 1, el modelo: las reglas del pedido y de sus productos (en el modelo y en la base), recibir, rechazar, los puntos de contacto y, en inventario, aumentar el stock (D-992 a D-1000) |
| **Pruebas** | Para cada mutante: `apps/pedidos/tests/test_models.py`, `TestAumentarElStock` y CP-106 de inventario, y CP-1852 de proveedores |
| **Ejecución anterior** | — (es la primera del módulo) |
| **Implementación** | [IMPL-172](../implementaciones/IMPL-172_modelo_de_pedidos.md) |
| **Método** | 32 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Las reglas de la base se cambian en la migración. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**Primera corrida: 29 de 32 detectados.** Sobrevivieron tres, y el autor decidió (respuestas 542 a 545, 19/11/2026):

- **B02**, equivalente: la regla de la base que relaciona el estado con sus datos ya rechaza cualquier otro estado. Se quitó `pedido_estado_valido` del modelo y de la migración `0001`, que todavía no se había subido; en desarrollo se deshizo y se volvió a aplicar (las tablas estaban vacías).
- **R03**: CP-1849 probaba un solo orden (recibir y después rechazar). Se agregó el paso 2, con el orden inverso.
- **A02**: ningún caso probaba que el stock cambiara entre leer el producto y sumar. Se agregó el paso 3 de CP-1853.

**Después de los cambios, R03 y A02 se detectan: 31 de 31, más B02 quitado por equivalente.**

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| P01 | sin el formato del código en el modelo | `pedidos/models.py` | Detectado (CP-1835) |
| P02 | un pendiente con fecha de finalización | `pedidos/models.py` | Detectado (CP-1836) |
| P03 | un finalizado sin fecha de finalización | `pedidos/models.py` | Detectado (CP-1836) |
| P04 | un rechazado sin razón | `pedidos/models.py` | Detectado (CP-1836) |
| P05 | la razón en uno no rechazado | `pedidos/models.py` | Detectado (CP-1836) |
| P06 | la aclaración en uno no rechazado | `pedidos/models.py` | Detectado (CP-1836) |
| P07 | el usuario sin relación con el automático | `pedidos/models.py` | Detectado (CP-1836) |
| B01 | la base no controla el formato del código | `0001_modelo_de_pedidos.py` | Detectado (CP-1835) |
| B02 | la base no controla el estado | `0001_modelo_de_pedidos.py` | Equivalente: la regla de los datos según el estado ya solo acepta los tres estados. Se quitó `pedido_estado_valido` del modelo y de la 0001 (respuesta 545) |
| B03 | la base no controla la razón | `0001_modelo_de_pedidos.py` | Detectado (CP-1836) |
| B04 | la base no controla los datos según el estado | `0001_modelo_de_pedidos.py` | Detectado (CP-1836) |
| B05 | la base no controla la aclaración | `0001_modelo_de_pedidos.py` | Detectado (CP-1836) |
| B06 | la base no controla el usuario | `0001_modelo_de_pedidos.py` | Detectado (CP-1836) |
| I01 | sin la cantidad mínima en el modelo | `pedidos/models.py` | Detectado (CP-1840) |
| I02 | sin la cantidad máxima en el modelo | `pedidos/models.py` | Detectado (CP-1840) |
| I03 | la base no controla la cantidad | `0001_modelo_de_pedidos.py` | Detectado (CP-1840) |
| I04 | sin el precio mínimo en el modelo | `pedidos/models.py` | Detectado (CP-1841) |
| I05 | la base no controla el precio | `0001_modelo_de_pedidos.py` | Detectado (CP-1841) |
| I06 | la base deja repetir un producto | `0001_modelo_de_pedidos.py` | Detectado (CP-1842) |
| R01 | recibe uno que no está pendiente | `pedidos/models.py` | Detectado (CP-1844) |
| R02 | recibir no suma el stock | `pedidos/models.py` | Detectado (CP-1843, CP-1845, CP-1849) |
| R03 | recibir sin bloquear el pedido | `pedidos/models.py` | Detectado (CP-1849, con el paso 2 agregado por esta mutación, respuesta 543) |
| R04 | recibir no es todo o nada | `pedidos/models.py` | Detectado (CP-1845) |
| X01 | rechaza uno que no está pendiente | `pedidos/models.py` | Detectado (CP-1848, CP-1849) |
| X02 | rechazar no controla la razón | `pedidos/models.py` | Detectado (CP-1847) |
| X03 | la aclaración con los espacios | `pedidos/models.py` | Detectado (CP-1846) |
| X04 | rechazar sin bloquear el pedido | `pedidos/models.py` | Detectado (CP-1849) |
| S01 | cualquier pedido frena la baja del producto | `pedidos/servicios.py` | Detectado (CP-1850) |
| S02 | los pedidos del proveedor, también los terminados | `pedidos/servicios.py` | Detectado (CP-1851, CP-1852) |
| S03 | los pedidos del proveedor sin ordenar | `pedidos/servicios.py` | Detectado (CP-1851) |
| A01 | aumenta con una cantidad que no es mayor a 0 | `inventario/models.py` | Detectado (CP-1854) |
| A02 | aumenta sobre el stock leído antes, sin releer | `inventario/models.py` | Detectado (CP-1853, con el paso 3 agregado por esta mutación, respuesta 544) |
