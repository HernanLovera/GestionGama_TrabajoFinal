# Pruebas — Fase roja 11 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 5, los catálogos que llegan por correo (D-847 a D-856) |
| **Pruebas** | `apps/proveedores/tests/test_buzon.py` (CP-1519 a CP-1534) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_10.md](Pruebas_FRoja_Proveedores_10.md) |
| **Cambios en el proyecto** | **Ninguno.** El estado inicial se armó en una copia. |

---

## 1. Método

En una copia del proyecto, las piezas vacías: `apps/proveedores/buzon.py` con `revisar_catalogos` que no hace nada y devuelve None; la tarea `revisar_catalogos_por_correo` y el comando `revisar_catalogos` que no hacen nada. Sin la programación de la tarea ni la configuración de la casilla en `base.py` (las pruebas la ponen).

**Ejecución** (en la copia, con una base de prueba propia): `pytest apps/proveedores/tests/test_buzon.py --create-db`.

## 2. Resumen

| Dato | Valor |
|---|---|
| Ejecuciones | **18** (16 CP) |
| Fallaron | **16** |
| Pasaron | **2** |

**Las 16 que fallan** lo hacen por lo que falta: no se revisa la casilla (los correos siguen sin leer, los catálogos no cambian, no se anuncia ni se avisa nada), no se registran las fallas, no hay bloqueo, la tarea no está programada y el comando no muestra nada. Ninguna falla por un error de las pruebas.

**Las 2 que pasan, y por qué está bien:** son de &quot;no ocurre&quot;: CP-1531 (sin la casilla configurada no se conecta) y CP-1532 paso 3 (con el bloqueo puesto no se conecta). La pieza vacía nunca se conecta. Se cubren en la mutación.

## 3. Resultado por caso de prueba

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1519 | `TestUnCatalogoPorCorreo::test_se_procesa_el_catalogo_del_proveedor` | FALLÓ | `assert None == 1` |
| CP-1520 | `TestUnCatalogoPorCorreo::test_un_catalogo_sin_cambios` | FALLÓ | `assert None == 1` |
| CP-1521 | `TestUnCatalogoPorCorreo::test_un_nombre_de_archivo_con_tildes_y_espacios` | FALLÓ | `AssertionError: assert [] == [('Lista de p....xlsx', True)]` |
| CP-1522 | `TestLosCorreosQueNoSonCatalogos::test_remitentes_que_no_son_proveedores_activos` | FALLÓ | `assert None == 2` |
| CP-1523 | `TestLosCorreosQueNoSonCatalogos::test_correos_sin_un_catalogo_adjunto` | FALLÓ | `assert None == 3` |
| CP-1524 | `TestLosAdjuntos::test_un_catalogo_entre_otros_adjuntos` | FALLÓ | `AssertionError: assert [('CEM001', D...l('1200.50'))] == [('TOR001', 990)]` |
| CP-1525 | `TestLosAdjuntos::test_mas_de_un_catalogo_adjunto` | FALLÓ | `assert [1] == []` |
| CP-1526 | `TestLosAdjuntos::test_un_catalogo_con_problemas` | FALLÓ | `AssertionError: assert [] == [('Catálogo r...ecio.', None)]` |
| CP-1527 | `TestVariosCorreos::test_se_procesan_en_el_orden_en_que_llegaron` | FALLÓ | `assert None == 3` |
| CP-1528 | `TestVariosCorreos::test_solo_los_no_leidos` | FALLÓ | `assert None == 0` |
| CP-1529 | `TestLasFallas::test_una_falla_inesperada_no_corta_la_revision` | FALLÓ | `assert None == 2` |
| CP-1530 | `TestLasFallas::test_no_se_puede_conectar_a_la_casilla[conexion]` | FALLÓ | `assert []` |
| CP-1530 | `TestLasFallas::test_no_se_puede_conectar_a_la_casilla[credenciales]` | FALLÓ | `assert []` |
| CP-1531 | `TestLasFallas::test_sin_la_casilla_configurada` | PASÓ | — |
| CP-1532 | `TestElBloqueo::test_una_revision_en_curso_bloquea_otra_hasta_30_minutos` | FALLÓ | `IndexError: list index out of range` |
| CP-1532 paso 3 | `TestElBloqueo::test_el_bloqueo_es_solo_de_la_revision_de_catalogos` | PASÓ | — |
| CP-1533 | `TestLaTareaYElComando::test_la_tarea_programada_cada_5_minutos` | FALLÓ | `assert 0 == 1` |
| CP-1534 | `TestLaTareaYElComando::test_el_comando_revisar_catalogos` | FALLÓ | `AssertionError: assert '' == 'Correos revisados: 1.'` |
