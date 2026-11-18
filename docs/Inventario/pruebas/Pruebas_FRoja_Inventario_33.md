# Pruebas — Fase roja 33 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento. Diseño nuevo del formulario, pedido por el autor |
| **Pruebas** | `apps/inventario/tests/test_vistas_fraccionar.py`: CP-253 reescrito |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 16) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_33.md](Pruebas_FVerde_Inventario_33.md) |
| **Cambios en el proyecto** | Con la aprobación del autor, CP-253 y D-138 pasan al diseño nuevo: un recuadro con el paquete, sus paquetes disponibles y el contenido de cada paquete, y debajo del campo la cuenta de lo que se va a fraccionar (0 al abrir; se actualiza mientras se escribe). |

---

## 1. Método

El diseño nuevo todavía no está implementado: la prueba se ejecutó en el proyecto, contra la plantilla actual (con los renglones "Paquetes disponibles: N", "Contenido de cada paquete: …" y "Por cada paquete se obtienen …"). La actualización de la cuenta mientras se escribe ocurre en el navegador (JavaScript), que las pruebas no ejecutan: la revisa el autor a mano (D-138).

**Ejecución:** `pytest apps/inventario/tests/test_vistas_fraccionar.py -k test_formulario_con_los_datos_del_paquete --create-db`.

## 2. Resultado

| CP | Caso | Resultado | Error obtenido |
|---|---|---|---|
| CP-253 | `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | FALLÓ | `assert 'el producto "caja de clavos 2 pulgadas" posee 40 paquetes disponibles para fraccionar. cada paquete contiene 100 unidades.' in ' fra…` |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]` | FALLÓ | `assert 'el producto "bolsa de cemento 25 kg" posee 12 paquetes disponibles para fraccionar. cada paquete contiene 25 kg.' in ' fraccionar bo…` |
| CP-253 | `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]` | FALLÓ | `assert 'el producto "bolsa de cal" posee 8 paquetes disponibles para fraccionar. cada paquete contiene 12,5 kg.' in ' fraccionar bolsa de ca…` |
| CP-253 | `test_formulario_con_los_datos_del_paquete[un_paquete-textos3]` | FALLÓ | `assert 'el producto "caja de clavos 2 pulgadas" posee 1 paquete disponible para fraccionar.' in ' fraccionar caja de clavos 2 pulgadas paque…` |

**4 de 4 casos fallan por su regla:** la plantilla actual no tiene el recuadro ni la cuenta del diseño nuevo.

**Próximo paso:** presentar al autor la plantilla nueva (con su JavaScript y sus estilos) y registrar `Pruebas_FVerde_Inventario_34.md`.
