# Pruebas — Fase roja 7 (TDD) — General

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Datos de ejemplo: los comandos `poblar_clientes` y `poblar_ventas` (D-1090 a D-1098) |
| **Pruebas** | CP-2003 (`apps/clientes/tests/test_comandos.py`) y CP-2004 a CP-2010 (`apps/ventas/tests/test_comandos.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_General_6.md](Pruebas_FRoja_General_6.md) |
| **Cambios en el proyecto** | Las pruebas y el documento de pruebas ([PRUEBAS_datos_de_ventas.md](PRUEBAS_datos_de_ventas.md)), aprobados por el autor (respuestas 781 a 794, 21/11/2026). |

---

## 1. Ejecución

En el proyecto: `pytest apps/clientes/tests/test_comandos.py apps/ventas/tests/test_comandos.py`. El hook black pasa con las pruebas.

Antes, en la copia del proyecto, con los dos comandos provisorios que solo lanzaban un error (borrados después): las 8 pruebas fallan recién al ejecutar `poblar_clientes` o `poblar_ventas`.

## 2. Resumen

**2 fallan y 6 no cargan (error al preparar los datos):** el comando `poblar_clientes` no existe, y las pruebas de `poblar_ventas` lo ejecutan al preparar sus datos; tampoco existe `poblar_ventas`.

## 3. Detalle

| Prueba | Tipo | Por qué |
|---|---|---|
| CP-2003 (`test_cargar_los_clientes_de_ejemplo`) | falla | `CommandError: Unknown command: 'poblar_clientes'`. |
| CP-2004 (`test_lo_que_necesita_poblar_ventas`) | falla | `CommandError: Unknown command: 'poblar_clientes'`, antes de llegar a `poblar_ventas`. |
| CP-2005 a CP-2010 (6 pruebas) | error al preparar los datos | `CommandError: Unknown command: 'poblar_clientes'`: los datos de las pruebas ejecutan `poblar_clientes`. |
