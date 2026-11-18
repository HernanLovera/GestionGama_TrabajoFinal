# IMPL-024: `fraccionar()` y la carga de lotes al fraccionar

| | |
|---|---|
| **Fecha** | 14/10/2026 |
| **Módulo** | Gestión de inventario (y punto de contacto en descuentos) |
| **Tipo de cambio** | Pruebas nuevas, punto de contacto con descuentos (DEP-07c) e implementación de una operación del dominio, con el ciclo operación vacía → fase roja → implementación → verde |
| **Aprobado por** | Autor del proyecto (14/10/2026) |
| **Decisiones** | D-39, D-48, D-49, D-52, D-69, D-71 a D-76 (nuevas) |
| **Pruebas** | CP-120 a CP-123 (nuevos) y CP-124 (integración, omitida) |
| **Documentación** | CU-25, CU-91, CO-29, DSD CO-29 (versión corregida por el autor), RF-04 |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Flujo | `:Sistema` → `fraccionar(cantidad)`. El empaquetado descuenta su stock, le aumenta el stock al fraccionado y, si es expirable, avisa a descuentos. Devuelve el empaquetado, el fraccionado y la propuesta de lotes (D-69, DSD CO-29). |
| Lotes al fraccionar | Descuentos descuenta los lotes del empaquetado desde el que vence primero, siempre (D-71). Si el fraccionado tiene descuento, arma una propuesta de lotes que **no se guarda**: se devuelve para que `:Sistema` abra CU-91 con ella precargada (D-72). La carga es obligatoria: "cancelar" es cargar a mano (D-73). |
| Punto de contacto | Uno solo, DEP-07c: `descontar_lotes_por_fraccionamiento(paquete, cantidad_a_fraccionar)`. Inventario lo llama solo si el producto es expirable. Responde `None` (el fraccionado no tiene descuento), `[]` (tiene descuento pero no hay propuesta: carga manual) o la propuesta. Si falla, el fraccionamiento no se completa (D-74, D-48). |
| Producto dado de baja | Fraccionarlo se rechaza (D-75). |
| Alta de un expirable | Los lotes se piden a partir del alta de su descuento (CU-90 → CU-91), no en el alta del producto (D-76). |
| Reposición automática | No forma parte de `fraccionar()`: según D-70, la revisa el guardado del empaquetado, en su propio paso. |

Durante la planificación se revisaron con el autor los DSD de CO-29 y CO-103. Se descartó crear un DSD propio para la interacción con descuentos (no es una operación del sistema) y se descartó guardar la propuesta (habría requerido cambios en el MR).

---

## 2. Qué se hizo

### 2.1 Punto de contacto (`apps/descuentos/servicios.py`)
Se agregó `descontar_lotes_por_fraccionamiento(paquete, cantidad_a_fraccionar)` (DEP-07c) después de los demás puntos de contacto. Lanza `NotImplementedError` hasta que se implemente el módulo de descuentos. Inventario la importa.

### 2.2 Implementación (`apps/inventario/models.py`)
`ProductoEmpaquetado.fraccionar(cantidad_a_fraccionar)`:
1. Rechaza si el producto está dado de baja (error general).
2. Toma la referencia a su fraccionado.
3. En una transacción:
   - descuenta el stock (`descontar_stock()`, que valida la cantidad y que el producto sea fraccionable);
   - le aumenta el stock al fraccionado (`aumentar_stock()`);
   - si es expirable, llama a DEP-07c.
4. Si algo falla, recarga el empaquetado y el fraccionado desde la base y vuelve a lanzar el error.
5. Devuelve `(empaquetado, fraccionado, propuesta_lotes)`.

**Diferencia con el código aprobado:** el código aprobado recargaba `self.producto_fraccionado` después de `self.refresh_from_db()`. Pero `refresh_from_db()` descarta la relación en memoria, así que se recargaba un objeto nuevo y no el que se había modificado (CP-123 falló: el fraccionado en memoria quedaba con 200). Se corrigió tomando la referencia al fraccionado **antes** de empezar y recargando ese mismo objeto.

### 2.3 Pruebas (`apps/inventario/tests/test_models.py`)

| CP | Qué verifica |
|---|---|
| CP-120 | Fraccionar un no expirable: stocks (37 y 300), estados, lo que devuelve y que no se avisa a descuentos. |
| CP-121 | Cantidad inválida (0 y 41, error en `cantidad_a_fraccionar`), producto no fraccionable y producto dado de baja: se rechaza y no cambia nada, ni en el objeto ni en la base. |
| CP-122 | Fraccionar un expirable avisa a descuentos con `(paquete, 2)` y devuelve su respuesta tal cual: propuesta, `[]` o `None`. |
| CP-123 | Si falla descuentos, el fraccionamiento se deshace (40 y 0, en el objeto y en la base). |
| CP-124 | Integración con descuentos reales, en las cuatro combinaciones de descuentos (omitida, D-52). |

Además, la constante `LOTES_AL_FRACCIONAR` (DEP-07c) y `from datetime import date`.

### 2.4 Documentación del proyecto
- **Documento de pruebas:** CP-120 a CP-124 y las decisiones D-71 a D-76.
- **`Dependencias_externas_inventario.md`:** contrato DEP-07c y sus casos.
- **Generador de reportes (área temporal):** ahora admite varias funciones de prueba para un mismo CP (CP-121 tiene tres).

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_15](../pruebas/Pruebas_FRoja_Inventario_15.md)), con la operación vacía | CP-120 a CP-123 fallaron por su regla (`assert None == (…)`, `DID NOT RAISE`, `cannot unpack non-iterable NoneType`). Pasan 245 casos. |
| Fase verde 13 ([Pruebas_FVerde_Inventario_13](../pruebas/Pruebas_FVerde_Inventario_13.md)), con la implementación | **254 pasan**, 26 fallan, 11 omitidas. Solo cambiaron los 9 casos de CP-120 a CP-123. |
| `ruff check` | Sin observaciones en `models.py` ni en `descuentos/servicios.py`. |

---

## 4. Problemas encontrados

| Problema | Solución |
|---|---|
| `refresh_from_db()` descarta la relación con el fraccionado, así que no se recargaba el objeto modificado (CP-123). | Tomar la referencia antes de empezar. |
| El generador de reportes suponía una función de prueba por CP. | Cuenta los CP distintos. |

---

## 5. Próximo paso

A definir por el autor:
- la reposición automática (D-70; reescribir CP-96 a CP-99);
- el aviso de carga de lotes por aumentos manuales (replantear CP-103 a CP-105);
- el campo del error de nombre repetido (CP-17, CP-28 y CP-30).
