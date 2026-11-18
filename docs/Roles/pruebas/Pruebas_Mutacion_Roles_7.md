# Pruebas — Mutación 7 — Roles

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de roles: la baja de un rol (paso 5) |
| **Pruebas** | `apps/roles/tests/test_baja_rol.py` y `apps/roles/tests/test_vistas_roles.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Roles_5.md](Pruebas_FVerde_Roles_5.md) |
| **Método** | 28 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**27 de 28 detectados; B02 no cubierto por decisión del autor.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| Los controles: el gerente y los roles que no se dan de baja | A01 a A06 | 6 |
| La confirmación: la lista de usuarios, su orden, el DNI, la marca, los textos y los botones | L01 a L13 | 13 |
| Aceptar: la baja, los mensajes, el anuncio y la recarga | B01 a B07 | 6 |
| Las plantillas: el botón y la lista de la ventana común | T01, T02 | 2 |

Entre los detectados está L01: contar los roles de cada usuario después de filtrar por el rol los cuenta mal (todos tendrían uno) y marcaría a todos con " — quedará sin roles". Lo detecta CP-1218 (Ana Gómez tiene dos roles).

## 2. El que sobrevivió

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| B02 | Si `dar_baja` rechaza la baja, se informa como una falla inesperada ("No se pudo dar de baja el rol.") en lugar del aviso del modelo | Al presionar Aceptar, la vista vuelve a controlar el rol leyéndolo de la base: un rol dado de baja antes lo encuentra ese control (CP-1221). El rechazo del modelo solo llega si otro pedido lo da de baja en el instante entre ese control y la baja, y ese momento no se prueba. | **No cubierto por decisión del autor**, como V15 de la mutación 5: no se hace por ahora la prueba de dos conexiones al mismo tiempo. No es equivalente: en ese instante cambiaría el mensaje. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_r5_*.txt`; runner `mutacion_roles5.py`).
