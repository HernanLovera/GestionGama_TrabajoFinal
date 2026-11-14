/**
 * Validacion del alta de clasificaciones — Gestion Gama
 * ============================================================================
 * Habilita el boton de alta solo cuando el nombre ingresado no esta vacio. El
 * largo maximo (30 caracteres) ya lo limita el propio campo, y el resto de las
 * reglas del nombre (por ejemplo, que no se repita) las valida el servidor.
 *
 * Esta comprobacion es de comodidad, no de seguridad: el servidor valida igual,
 * porque nada impide enviar el formulario sin pasar por el navegador.
 *
 * Vive en un archivo propio y no dentro del fragmento que lo usa porque HTMX
 * lo reemplaza tras cada alta o baja. Un script enganchado directamente al
 * campo dejaria de funcionar en cuanto ese campo fuera reemplazado por otro.
 */

/**
 * Ajusta el estado del boton segun el contenido del campo.
 *
 * @param {HTMLElement} campo  Campo de texto del formulario de alta.
 */
function actualizarBotonAlta(campo) {
    const formulario = campo.closest(".clasificacion-alta");

    if (!formulario) return;

    const boton = formulario.querySelector(".btn-agregar-clasificacion");

    if (!boton) return;

    const valor = campo.value.trim();

    boton.disabled = valor === "";
}


/*
 * Se escucha sobre el documento entero y no sobre el campo: HTMX reemplaza el
 * fragmento tras cada operacion, de modo que el campo actual deja de existir y
 * aparece uno nuevo en su lugar.
 */
document.addEventListener("input", function (evento) {
    if (!evento.target.matches(".campo-clasificacion")) return;

    actualizarBotonAlta(evento.target);
});


/*
 * Tras cada intercambio de HTMX se reevalua el estado del boton: el campo puede
 * venir con contenido si el alta anterior fallo, y sin esto el boton quedaria
 * deshabilitado sobre un valor que el usuario ya escribio.
 */
document.body.addEventListener("htmx:afterSwap", function () {
    document.querySelectorAll(".campo-clasificacion").forEach(actualizarBotonAlta);
});
