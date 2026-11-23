# Pruebas — Fase verde 9 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 4, la pantalla de los logs (D-1188 a D-1204) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2146 a CP-2163 (`apps/auditoria/tests/test_vistas_logs.py`) y CP-2138 (`apps/auditoria/tests/test_cobertura.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_pantalla_logs.md](PRUEBAS_auditoria_pantalla_logs.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_9.md](Pruebas_FRoja_Auditoria_9.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 1026): la pantalla de logs con sus filtros y la ventana de cada log; el campo `JSONConOrden` y la migración `0002_instancias_en_orden`, aplicada a la base de desarrollo con su respaldo previo (`respaldos/gamagestion_antes_auditoria_json_20261123.dump`), con el permiso del autor; la entrada &quot;Auditoria&quot; del menú y la dirección `/auditoria/`. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2197 pasan, 1 falla, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4054 pasan, 1 falla (CP-2138, esperada) y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

**La falla esperada.** CP-2138 (D-1180) falla solo por &quot;Reporte de auditoría generado&quot;, que tendrá su caso en el paso 6.

## 2. Lo que pasó antes, en la copia

- **El orden de los datos.** Con la implementación, 12 de las 17 pruebas de la pantalla pasaron; las 5 de la ventana fallaron porque las instancias, guardadas como `jsonb`, volvían de la base con las claves reordenadas por su largo. El autor eligió guardarlas como `json` (respuesta 1024 d, D-1204) y se agregó CP-2163.
- **El campo propio.** Cambiar solo el tipo de la columna no alcanzaba: Django envía el dato marcado como `jsonb` y la base lo habría reordenado antes de guardarlo; el campo lo envía como texto JSON, y al leerlo acepta el dato ya convertido.
- Con todo eso, en la copia pasaron las 18 pruebas de la pantalla y las 96 de auditoría de los nueve módulos.

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2146 a CP-2163 (18 pruebas) | pasan |
| CP-2138 | falla, esperada (D-1180): solo por el reporte de auditoría |
| Las pruebas de auditoría de los nueve módulos (con el campo nuevo) | pasan, sin cambios |

## 4. Después de la fase verde

La mutación mostró que faltaba un caso: un texto con forma de fecha que no existe (&quot;2026-02-31&quot;) se muestra tal cual (mutante V07). Con el acuerdo del autor (respuesta 1027), se agregó a CP-2161 el dato `comentario` con ese valor, en la prueba y en la sección 4 del documento. En el proyecto, las 18 pruebas de la pantalla pasan (`pytest apps/auditoria/tests/test_vistas_logs.py`) y el hook black pasa; el cambio es solo de la prueba, que no comparte nada con el resto de la suite.
