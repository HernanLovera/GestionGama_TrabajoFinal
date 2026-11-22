# IMPL-185: el modelo del módulo de informes

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Informes estadísticos (modelo) |
| **Tipo de cambio** | Paso 1 del plan del módulo: decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (20/11/2026): el plan (respuesta 693), las respuestas 694 a 705, el documento, las pruebas, la implementación y la migración |
| **Decisiones** | D-1047 a D-1051 ([PRUEBAS_informes_modelos.md](../pruebas/PRUEBAS_informes_modelos.md)) |
| **Pruebas** | CP-1959 a CP-1965 (`apps/informes/tests/test_models.py`) |

---

## 1. Qué se resolvió

- **La aplicación `informes`**, agregada a `INSTALLED_APPS`, y `weasyprint==70.0` en `requirements.txt` (agregado por el autor; se usa desde el paso 4).
- **`InformeVenta`:** el código (`INF-` y ocho dígitos, único), el usuario (vacío solo en el automático), `es_automatico`, la fecha y hora de creación, el período (`periodo_desde`, el primer día de un mes; `periodo_hasta`, el último día de un mes; el comienzo no posterior al fin) y el archivo (en `informes/`, hasta 200 caracteres). El modelo informa cada error en su dato y la base lo controla con seis reglas.
- **`InformeVenVenta` e `InformeVenReserva`:** las ventas y las reservas que entraron en el informe, cada una una sola vez por informe, y en cualquier cantidad de informes.
- **Nada se borra:** el usuario, las ventas y las reservas de un informe, y el informe con ventas o reservas, están protegidos.
- **Los nombres de las relaciones** (respuesta 704, como en los otros módulos): `informe.ventas`, `informe.reservas`, `venta.informes`, `reserva.informes` y `usuario.informes`.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/informes/__init__.py`, `apps/informes/apps.py`, `apps/informes/migrations/__init__.py` | Nuevos: la aplicación. |
| `apps/informes/models.py` | Nuevo: `InformeVenta`, `InformeVenVenta` e `InformeVenReserva`. |
| `apps/informes/migrations/0001_inicial.py` | Nueva: las tres tablas y sus reglas. Aplicada con el permiso del autor, después del respaldo `gamagestion_antes_informes_20261120.dump`. |
| `config/settings/base.py` | `"apps.informes"` en `INSTALLED_APPS` (a pedido del autor). |
| `requirements.txt` | `weasyprint==70.0` (lo agregó el autor). |
| Pruebas | Nuevos: `apps/informes/tests/conftest.py` y `apps/informes/tests/test_models.py`. |
| Documentos | D-1047 a D-1051 y CP-1959 a CP-1965; `Extras/Cambios_pendientes_documentacion3.md`, secciones 1.1 y 1.12 (nueva). |

## 3. Registros

- [Pruebas_FRoja_Informes_1.md](../pruebas/Pruebas_FRoja_Informes_1.md): las 21 pruebas no cargan (no existe el modelo).
- [Pruebas_FVerde_Informes_1.md](../pruebas/Pruebas_FVerde_Informes_1.md): la suite completa, 3817 pasan, ninguna falla, 1 omitida (CP-281); después, el cambio de CP-1965.
- [Pruebas_Mutacion_Informes_1.md](../pruebas/Pruebas_Mutacion_Informes_1.md): 28 de 28 detectados.

## 4. Pendiente

- **Paso 4:** `siguiente_codigo` (de ventas) arma el nombre del campo del código como `cod_` y el nombre del modelo, que para `InformeVenta` sería `cod_informeventa`, no `cod_informe`: se plantea al generar el informe.
- **Al desplegar:** instalar Pango en el servidor antes de `pip install` (paso 11).
- **Sigue:** el paso 2, el cálculo de los datos del informe.
