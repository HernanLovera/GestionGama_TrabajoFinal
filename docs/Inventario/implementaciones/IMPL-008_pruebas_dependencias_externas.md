# IMPL-008 — Pruebas de las dependencias de inventario con otros módulos

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas y documentación de pruebas (fase roja de TDD; sin cambios en el código de la aplicación) |
| **Aprobado por** | Autor del proyecto (09/10/2026) |
| **Decisiones** | D-39 a D-52 |
| **Relevamiento** | [Dependencias_externas_inventario.md](../pruebas/Dependencias_externas_inventario.md) |

---

## 1. Motivo

Las reglas de inventario que dependen de módulos no implementados (pedidos, proveedores, reservas, descuentos) estaban fuera de las pruebas. El autor pidió probarlas ya, simulando esos módulos (*mocks*) en el punto de contacto, y dejar pruebas de integración completas omitidas hasta implementarlos.

---

## 2. Qué se hizo

### 2.1 Relevamiento y acuerdos

- Revisión de CU, contratos, DSD y requisitos para identificar las dependencias (DEP-01 a DEP-09).
- El autor decidió:
  - **Dónde vive cada punto de contacto:** en `servicios.py` del módulo futuro, con esqueleto de app donde no exista (D-39).
  - **Simuladores:** los declara cada prueba según su situación (D-40), y solo en fronteras entre módulos (D-43).
  - **Reposición:** CU-25 la inicia automáticamente y CU-26 pregunta en la pantalla (D-41, D-47).
  - **Fuera del modelo:** notificaciones, auditoría (D-42) y contraseña del gerente (D-45).
  - **Fallas:** si un módulo falla, el proceso no se completa (D-44, D-48).
  - **Bajas rechazadas:** la de algo ya dado de baja (D-49) y la del fraccionado por separado (D-50).
  - **Qué consulta cada dependencia:** a pedidos y consultas, solo empaquetados (D-51).
  - **Integración:** pruebas omitidas hasta implementar cada módulo (D-52).
- Contratos aprobados de las funciones de contacto (DEP-01 a DEP-05, DEP-07a y DEP-07b).

### 2.2 Archivos modificados

| Archivo | Cambio |
|---|---|
| `apps/inventario/tests/test_models.py` | 25 pruebas nuevas (CP-88 a CP-112, de las cuales CP-106 a CP-112 están omitidas). Modificadas: CP-13 y CP-36 (verifican solo el resultado, D-46), CP-22, CP-72, CP-81 y CP-82 (declaran sus simuladores) y CP-83 (el fraccionado no se da de baja por separado, D-50). Se agregaron las rutas de reemplazo de cada dependencia y la ayuda `sin_pendientes()`. |
| `docs/pruebas/PRUEBAS_inventario_modelos.md` | 112 casos; decisiones D-39 a D-52; alcance actualizado; tabla de puntos de contacto; estrategia con simuladores y pruebas omitidas; nuevos cambios a la documentación del TF (§8.6 y §8.7). |
| `docs/pruebas/Dependencias_externas_inventario.md` | Relevamiento, decisiones, contratos y tabla de pruebas. |

### 2.3 Cambios para la documentación del TF

Se registraron en la §8.7 del documento de pruebas. El más importante: **CU-25, secuencia alternativa 6**, hoy indica que la reposición se inicia "si el usuario confirma", pero el autor definió que es automática (D-41).

---

## 3. Estado de la suite al finalizar

Detalle en [Pruebas_FRoja_Inventario_4](../pruebas/Pruebas_FRoja_Inventario_4.md).

| Resultado | Casos |
|---|---|
| Pasan | 29 |
| Fallan | 44 |
| Error de preparación | 178 |
| Omitidas | 7 |

Es la fase roja esperada. La mayoría de los errores se deben a que `FormulaCalculo.vigente()` todavía no existe.

---

## 4. Problemas encontrados

| # | Problema | Resolución |
|---|---|---|
| 1 | Al agregar los casos de "baja de algo ya dado de baja", la numeración quedó fuera de orden (CP-105 seguido de CP-94). | Detectado por el autor. Se renumeró en el orden del documento (CP-94 a CP-105) y se reordenó el código para que siga el mismo orden. Se verificó automáticamente que CP-01 a CP-112 aparecen seguidos y sin repetidos. |
| 2 | Dos pruebas (CP-13, CP-36) simulaban una pieza interna de inventario. | Reescritas para verificar solo el resultado (D-46). |
| 3 | La propuesta inicial ubicaba los puntos de contacto en inventario y juntaba la verificación de la contraseña con la modificación de la fórmula. | Corregido según las explicaciones del autor: las funciones van en el módulo futuro (D-39), y la contraseña la verifica `:Sistema` (D-45). |
| 4 | El generador de reportes asumía 87 casos y no contemplaba pruebas omitidas. | Se generalizó: cuenta los CP del archivo de pruebas y muestra las omitidas con el código `s`. |

---

## 5. Próximos pasos

1. Crear los esqueletos de las apps `pedidos` y `proveedores`, y las funciones de contacto en `pedidos`, `proveedores`, `ventas` (solo el archivo) y `descuentos`, previa aprobación del autor.
2. Implementar `FormulaCalculo.vigente()` y `dar_baja()`. Antes de eso, resolver las consultas pendientes: el renombre de `obtener()` y el error general de `dar_baja()`.
