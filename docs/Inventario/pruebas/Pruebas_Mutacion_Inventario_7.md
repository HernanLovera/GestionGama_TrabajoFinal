# Pruebas: verificación por mutación, Inventario, ejecución 7

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (modelo): el código identificador solo admite letras mayúsculas y dígitos (D-104) |
| **Pruebas** | `apps/inventario/tests/test_models.py`, con foco en los 4 casos nuevos de CP-39 y CP-58 |
| **Documento de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) |
| **Fase roja** | [Pruebas_FRoja_Inventario_24.md](Pruebas_FRoja_Inventario_24.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_6.md](Pruebas_Mutacion_Inventario_6.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

El mismo de las verificaciones anteriores: en una copia del proyecto (base de prueba `test_gamagestion_mutacion7`; línea base: 296 casos del modelo pasan y 12 se omiten), cada mutación rompe la regla del validador del código de una forma distinta; se corren todas las pruebas del modelo y se registra qué casos pasan a fallar. Después se restaura la copia.

**Comando por mutación** (en la copia): `pytest apps/inventario/tests/test_models.py --no-migrations --create-db`

---

## 2. Resultado por mutación

| Mutación | Regla alterada | CP que deberían detectarla | CP que la detectaron | Resultado | Casos que fallan |
|---|---|---|---|---|---|
| M01 | el código acepta minúsculas | CP-39, CP-58 | CP-39, CP-58 (4 casos) | Detectada | `test_formato_del_codigo[Tor001-False]`, `test_formato_del_codigo[a1-False]`, `test_formato_del_codigo[tor001-False]`, `test_formato_del_codigo_del_fraccionado[clv001f]` |
| M02 | el código solo se revisa al principio (acepta lo que siga) | CP-39, CP-58 | CP-39, CP-58 (9 casos) | Detectada | `test_formato_del_codigo[TOR 001-False]`, `test_formato_del_codigo[TOR#01-False]`, `test_formato_del_codigo[TOR-001-False]`, `test_formato_del_codigo[TOR.01-False]`, `test_formato_del_codigo[TOR001-F-False]`, `test_formato_del_codigo[Tor001-False]`, `test_formato_del_codigo_del_fraccionado[CLV 001F]`, `test_formato_del_codigo_del_fraccionado[CLV#1]`, `test_formato_del_codigo_del_fraccionado[CLV-001F]` |
| M03 | el código acepta minúsculas después de la primera letra | CP-39 | CP-39 (1 caso) | Detectada | `test_formato_del_codigo[Tor001-False]` |

---

## 3. Casos nuevos y la mutación de su regla

| CP | Caso | Mutaciones que lo hacen fallar |
|---|---|---|
| CP-39 | `test_formato_del_codigo[Tor001-False]` | M01, M02, M03 |
| CP-39 | `test_formato_del_codigo[a1-False]` | M01 |
| CP-58 | `test_formato_del_codigo_del_fraccionado[clv001f]` | M01 |
| CP-39 | `test_formato_del_codigo[tor001-False]` | M01 |

---

## 4. Conclusión

- **Se detectan las 3 mutaciones.**
- **Los 4 casos nuevos fallan cuando el código acepta minúsculas (M01).** Con la fase roja 24, cada uno tiene las dos evidencias.
- M02 (el código solo se revisa al principio) también la detectan los casos que ya existían (espacios, guiones, símbolos), y M03 (minúsculas después de la primera letra) la detecta "Tor001".

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion7/catalogo.py`, `mutacion7/ejecutar.py`, `mutacion7/res_MNN.xml` y `mutacion7/resultados.json`.
