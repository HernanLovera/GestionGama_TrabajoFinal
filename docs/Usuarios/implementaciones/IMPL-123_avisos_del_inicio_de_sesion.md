# IMPL-123: Los avisos del inicio de sesión, con un formulario

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios |
| **Tipo de cambio** | Corrección de la revisión del 11/11/2026 (la vista leía la dirección directo): decisión, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto: el nombre `AvisosLoginForm`, los valores exactos que muestran cada aviso, cómo queda la vista, lo que no cambia, la sección nueva del documento de pruebas, la implementación y el cierre de S07 (los valores con espacios y `strip=False`) |
| **Decisiones** | D-676 (en [PRUEBAS_usuarios_pantallas.md](../pruebas/PRUEBAS_usuarios_pantallas.md)) |
| **Pruebas** | CP-1277, nuevo |
| **Documentación** | Ninguna del TF: corrige cómo está hecha la pantalla, no lo que hace el sistema (D-246, D-598) |

---

## 1. Qué se resolvió

- **La pantalla del inicio de sesión ya no lee la dirección directo.** Las marcas `sesion_vencida` y `registro` pasan por el formulario `AvisosLoginForm`, y la vista usa solo su `cleaned_data`, como el resto del proyecto.
- **Cada aviso sale solo con el valor exacto** que pone el sistema: `sesion_vencida=1` y `registro=pendiente`. Antes, el de la sesión vencida salía con cualquier valor, también vacío; ahora no salen con otros valores, con espacios alrededor o con un carácter nulo, y ninguno da error.
- **No cambia lo demás:** los avisos se miran solo al mostrar la pantalla, pueden salir los dos a la vez y, con la sesión iniciada, se va a la primera pantalla.

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja 9 | Fallan 4 de las 10 ejecuciones de CP-1277 (los valores que antes mostraban el aviso de más). | [Pruebas_FRoja_Usuarios_9.md](../pruebas/Pruebas_FRoja_Usuarios_9.md) |
| Fase verde 12 | **2675 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_12.md](../pruebas/Pruebas_FVerde_Usuarios_12.md) |
| Mutación 15 | 11 de 12: S07 (los espacios de los extremos) se cierra con valores nuevos en el paso 5 y `strip=False`. | [Pruebas_Mutacion_Usuarios_15.md](../pruebas/Pruebas_Mutacion_Usuarios_15.md) |
| Fase verde 13 | **2677 pasan, 2 fallan (Pedidos, esperado), 6 omitidas.** | [Pruebas_FVerde_Usuarios_13.md](../pruebas/Pruebas_FVerde_Usuarios_13.md) |
| Mutación 16 | **13 de 13.** | [Pruebas_Mutacion_Usuarios_16.md](../pruebas/Pruebas_Mutacion_Usuarios_16.md) |

## 3. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/forms.py` | `AvisosLoginForm`: dos campos de texto opcionales, sin quitar los espacios, y un `clean_…` por campo que da True solo con el valor exacto. |
| `apps/usuarios/views/sesion.py` | `login_vista`, al mostrar la pantalla, controla las marcas con `AvisosLoginForm` y toma los avisos de `cleaned_data`; si el formulario no es válido, no muestra ninguno. |

Sin cambios en la base de datos ni en las plantillas.

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| Pautas de seguridad del autor | Lo que llega en la dirección se controla en el formulario y la vista usa su `cleaned_data`. Sin violaciones. |
| `pytest` | Ver la sección 2. |
| Verificación manual | A cargo del autor: dejar vencer la sesión (o cerrarla en otra pestaña) y hacer un pedido, y registrarse: los dos avisos siguen saliendo. |

## 5. Para tener en cuenta

- **Respaldo de los archivos originales:** `scratchpad/respaldo_sesion_form` (con el documento de pruebas, su generador y `test_sesion.py`).
- **Un incidente al aplicar `strip=False`:** se copió `forms.py` desde la copia mientras la mutación tenía un mutante aplicado; se detectó al revisar la diferencia y se restauró desde el respaldo antes de correr la fase verde 13, aplicando solo el cambio aprobado.
- **IMPL-096** había dejado `?sesion_vencida` como estaba; esta corrección lo reemplaza, por pedido del autor en la revisión del 11/11/2026.
