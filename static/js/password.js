/**
 * Mostrar y ocultar contrasenas — Gestion Gama
 * ============================================================================
 * Alterna entre texto plano y puntos en los campos de contrasena.
 *
 * Vive en un archivo propio y no dentro del modal que lo usa porque HTMX
 * inserta esos modales despues de cargada la pagina. Un script enganchado
 * directamente al boton no lo encontraria: en el momento en que se ejecuta,
 * el boton todavia no existe.
 *
 * Se resuelve escuchando los clics sobre el documento entero y preguntando si
 * el elemento pulsado es uno de estos botones. Asi funciona con cualquier
 * campo de contrasena que aparezca, sin importar cuando ni como llego a la
 * pagina.
 */

document.addEventListener("click", function (evento) {
    const boton = evento.target.closest(".btn-ver-password");

    if (!boton) return;

    // El campo es el hermano anterior dentro del mismo envoltorio. Se busca
    // asi y no por identificador para que el codigo sirva aunque haya mas de
    // un campo de contrasena en la misma pantalla.
    const envoltorio = boton.closest(".password-envoltorio");
    const campo = envoltorio ? envoltorio.querySelector("input") : null;

    if (!campo) return;

    const visible = campo.type === "text";

    campo.type = visible ? "password" : "text";

    // La clase decide cual de los dos iconos muestra el CSS: el ojo abierto o
    // el tachado.
    boton.classList.toggle("visible", !visible);
});
