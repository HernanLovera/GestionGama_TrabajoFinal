# Pruebas — Fase verde 7 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores: paso 5, los catálogos que llegan por correo (D-847 a D-857) |
| **Pruebas** | `apps/proveedores/tests/test_buzon.py` (CP-1519 a CP-1534) |
| **Documento de pruebas** | [PRUEBAS_proveedores_modelos.md](PRUEBAS_proveedores_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_11.md](Pruebas_FRoja_Proveedores_11.md) |
| **Cambios en el proyecto** | La implementación aprobada por el autor (14/11/2026): `apps/proveedores/buzon.py`, la tarea `revisar_catalogos_por_correo` y el comando `revisar_catalogos`. El autor agregó en `config/settings/base.py` la configuración de la casilla (`CATALOGOS_IMAP_*`) y la tarea `revisar-catalogos-por-correo` (cada 5 minutos). Sin migración. Detalle en IMPL-151. |

---

## 1. Ejecución

- En el proyecto: `pytest apps/proveedores`, y la suite completa en dos partes por la memoria de la máquina (`--ignore=apps/ventas` y `apps/ventas`).
- Después de agregar los pasos de D-857 (por la [mutación 6](Pruebas_Mutacion_Proveedores_6.md)), de nuevo `pytest apps/proveedores`.

## 2. Resumen

| Ejecución | Pasan | Fallan | Omitidas |
|---|---|---|---|
| Proveedores | 314 | 2 | 0 |
| Suite completa, sin ventas | 2385 | 4 | 6 |
| Suite completa, ventas | 739 | 0 | 0 |
| **Suite completa** | **3124** | **4** | **6** |
| Proveedores, con los pasos de D-857 | 318 | 2 | 0 |

Las que fallan son las esperadas: CP-1443 y CP-1444 (las pestañas de los pasos 7 y 12, D-799) y CP-1148 y CP-1149 (el botón Pedidos). Respecto de la [fase verde 6](Pruebas_FVerde_Proveedores_6.md) (3105 pasan), suman las 18 ejecuciones del paso 5 y CP-1494 paso 2; con D-857, 4 ejecuciones más en proveedores.

## 3. Resultado por caso de prueba (con los pasos de D-857)

| CP | Prueba | Resultado | Error obtenido |
|---|---|---|---|
| CP-1519 | `TestUnCatalogoPorCorreo::test_se_procesa_el_catalogo_del_proveedor` | PASÓ | — |
| CP-1520 | `TestUnCatalogoPorCorreo::test_un_catalogo_sin_cambios` | PASÓ | — |
| CP-1521 | `TestUnCatalogoPorCorreo::test_un_nombre_de_archivo_con_tildes_y_espacios` | PASÓ | — |
| CP-1521 paso 2 | `TestUnCatalogoPorCorreo::test_la_extension_en_mayusculas` | PASÓ | — |
| CP-1522 | `TestLosCorreosQueNoSonCatalogos::test_remitentes_que_no_son_proveedores_activos` | PASÓ | — |
| CP-1523 | `TestLosCorreosQueNoSonCatalogos::test_correos_sin_un_catalogo_adjunto` | PASÓ | — |
| CP-1524 | `TestLosAdjuntos::test_un_catalogo_entre_otros_adjuntos` | PASÓ | — |
| CP-1525 | `TestLosAdjuntos::test_mas_de_un_catalogo_adjunto` | PASÓ | — |
| CP-1526 | `TestLosAdjuntos::test_un_catalogo_con_problemas` | PASÓ | — |
| CP-1527 | `TestVariosCorreos::test_se_procesan_en_el_orden_en_que_llegaron` | PASÓ | — |
| CP-1528 | `TestVariosCorreos::test_solo_los_no_leidos` | PASÓ | — |
| CP-1529 | `TestLasFallas::test_una_falla_inesperada_no_corta_la_revision` | PASÓ | — |
| CP-1529 paso 2 | `TestLasFallas::test_una_falla_al_buscar_al_proveedor` | PASÓ | — |
| CP-1530 | `TestLasFallas::test_no_se_puede_conectar_a_la_casilla[conexion]` | PASÓ | — |
| CP-1530 | `TestLasFallas::test_no_se_puede_conectar_a_la_casilla[credenciales]` | PASÓ | — |
| CP-1530 paso 4 | `TestLasFallas::test_la_conexion_se_corta_a_mitad_de_la_revision` | PASÓ | — |
| CP-1530 paso 5 | `TestLasFallas::test_falla_al_cerrar_la_sesion` | PASÓ | — |
| CP-1531 | `TestLasFallas::test_sin_la_casilla_configurada` | PASÓ | — |
| CP-1532 | `TestElBloqueo::test_una_revision_en_curso_bloquea_otra_hasta_30_minutos` | PASÓ | — |
| CP-1532 paso 3 | `TestElBloqueo::test_el_bloqueo_es_solo_de_la_revision_de_catalogos` | PASÓ | — |
| CP-1533 | `TestLaTareaYElComando::test_la_tarea_programada_cada_5_minutos` | PASÓ | — |
| CP-1534 | `TestLaTareaYElComando::test_el_comando_revisar_catalogos` | PASÓ | — |
