# IMPL-005 — Excluir la carpeta `docs/` del repositorio

| | |
|---|---|
| **Fecha** | 09/10/2026 |
| **Tipo de cambio** | Configuración del repositorio |
| **Solicitado por** | Autor del proyecto (09/10/2026) |

## 1. Qué se hizo

Se agregó al final de `.gitignore`:

```
# Documentación del trabajo final (no se sube al repositorio)
docs/
```

## 2. Verificación

| Comprobación | Resultado |
|---|---|
| ¿`docs/` tenía archivos ya versionados? (`git ls-files docs`) | No: nunca se subió. No hizo falta quitar nada del índice. |
| `git status docs` | Ya no aparece como carpeta sin seguimiento. |
| `git check-ignore -v docs/pruebas/PRUEBAS_inventario_modelos.md` | Ignorado por la regla `docs/` de `.gitignore` (línea 15). |

## 3. Problemas encontrados

| # | Problema | Resolución |
|---|---|---|
| 1 | `.gitignore` no terminaba con salto de línea; agregar la regla directamente la habría pegado a `.docker/`. | Se agregó un salto de línea antes de la nueva regla. |

## 4. Observación

Los archivos de `docs/` (TF, modelo relacional, documentos de pruebas y registros de implementación) quedan solo en la copia local del proyecto. Conviene tener un respaldo propio de esa carpeta, porque Git ya no la protege.
