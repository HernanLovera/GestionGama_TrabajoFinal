# IMPL-141: Los campos autocompletados con el tema

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulos** | Todas las pantallas (los estilos comunes) |
| **Tipo de cambio** | Corrección visual encontrada por el autor, sin pruebas nuevas (decisión del autor: es solo de estilos) |
| **Aprobado por** | Autor del proyecto: una regla general en `modales.css` para todos los campos, después de revisar que no choca con otros estilos |
| **Decisiones** | Ninguna nueva |
| **Pruebas** | Ninguna nueva ni modificada |

---

## 1. Qué se resolvió

- **El problema:** al elegir una sugerencia de autocompletado del navegador (por ejemplo, el correo guardado en el inicio de sesión), el campo se pintaba con fondo blanco y texto negro, que no acompañan el tema.
- **El arreglo:** una regla para los campos autocompletados (`input:-webkit-autofill`, también al pasar el mouse y con el foco). Una transición que tarda días en empezar le impide al navegador cambiar el fondo, así que cada campo conserva el suyo (transparente en el inicio de sesión, el del tema en las ventanas). El texto y el cursor toman el color de los campos del tema (`--input-texto`), que cambia con el tema claro y el oscuro.
- **Por qué no choca con otros estilos:** solo actúa mientras el campo está autocompletado, no le pone ningún fondo, y todas las reglas de campos del sistema ya usan `--input-texto` para el texto. El único efecto secundario: mientras un campo está autocompletado, el cambio de color del borde al pasar el mouse es instantáneo en vez de suave.
- **Sin el selector `:autofill`:** si un navegador no reconoce uno de los selectores, descarta la regla entera; `:-webkit-autofill` lo reconocen Chrome, Edge, Firefox y Safari.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `static/css/modales.css` | Nueva sección &quot;Campos autocompletados&quot;, al final: la regla para `input:-webkit-autofill`, `:hover` y `:focus`. `modales.css` lo cargan todas las pantallas (por `base.html`). |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| Pruebas de estilos (`apps/comun/tests/test_estilos.py`), en una copia | 4 pasan. |
| Verificación manual | A cargo del autor: en el inicio de sesión (recargando con Ctrl+F5), elegir el correo sugerido por el navegador y ver el campo con el fondo y el color del tema, en el tema claro y en el oscuro; lo mismo en el registro y en los formularios con campos de correo. |

## 4. Para tener en cuenta

- **Respaldo del archivo original:** `scratchpad/respaldo_autocompletado`.
