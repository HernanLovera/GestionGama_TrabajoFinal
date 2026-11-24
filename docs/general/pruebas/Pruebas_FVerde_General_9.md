# Pruebas — Fase verde 9 (TDD) — Las pruebas de despliegue (parte de la PC)

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | General: las pruebas de despliegue (D-1299). |
| **Pruebas** | CP-2275 (`apps/comun/tests/test_produccion.py::TestLaRevisionDeSeguridad`). Los casos del servidor (CP-2276 a CP-2283) se ejecutan con `deploy/verificar_despliegue.sh` y se registran aparte. |
| **Ejecución anterior** | [Pruebas_FVerde_General_8.md](Pruebas_FVerde_General_8.md) |
| **Cambios en el proyecto** | Aprobados por el autor (respuesta 1252, 24/11/2026): [PRUEBAS_despliegue.md](PRUEBAS_despliegue.md), la prueba y el script `deploy/verificar_despliegue.sh`. Sin cambios en el código del sistema. |

---

## 1. Sin fase roja

La prueba verifica una configuración que ya existe (`config/settings/production.py`): no hubo código que implementar, así que no hubo fase roja.

## 2. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/comun --create-db`. Los hooks (black, ruff y bandit) pasan.

## 3. Resumen

- **37 pasan y ninguna falla.**
- Pasa CP-2275: la revisión de seguridad de Django, con la configuración del servidor, no avisa nada (&quot;System check identified no issues (1 silenced).&quot;).

## 4. La prueba detecta un problema

En una copia del proyecto, dos cambios en `production.py`, de a uno, restaurando el archivo después de cada uno:

| Cambio | Resultado |
|---|---|
| Sin la redirección a HTTPS (`SECURE_SSL_REDIRECT = False`) | CP-2275 falla |
| Sin silenciar W021 (`SILENCED_SYSTEM_CHECKS = []`) | CP-2275 falla |
