/* ============================================================================
   CONTROL DE LA PANTALLA DE CARGA — Gestión Gama
   ----------------------------------------------------------------------------
   Este bloque va dentro de un <script> en base.html, después del include del
   partial de carga y después de que HTMX se haya cargado.

   Decide cuándo mostrar y ocultar la superposición, cubriendo los tres tipos de
   proceso que existen en el sistema:

     1. Envío de formularios (login, filtros de inventario, altas y bajas)
     2. Navegación entre pantallas mediante enlaces
     3. Peticiones de HTMX (fragmentos que se cargan sin recargar la página)
   ============================================================================ */

(function () {
    "use strict";

    const overlay = document.getElementById("cargando-overlay");
    const texto = document.getElementById("cargando-texto");

    // Sin overlay en la página no hay nada que controlar. Se sale en silencio
    // en lugar de fallar, para que el script no rompa pantallas que no lo
    // incluyan.
    if (!overlay) return;

    // Retraso antes de mostrar la superposición.
    //
    // Sin esto, una respuesta que llega en 80 ms produciría un destello: la
    // pantalla aparecería y desaparecería casi al instante, lo que se percibe
    // como un parpadeo molesto y no como información útil. Con este margen, las
    // operaciones rápidas se resuelven sin que el usuario vea nada, y la
    // pantalla solo aparece cuando la espera es real.
    const RETRASO_MS = 220;

    let temporizador = null;

    /**
     * Programa la aparición de la pantalla de carga.
     *
     * @param {string} mensaje  Texto a mostrar. Por defecto, "Procesando".
     */
    function mostrar(mensaje) {
        if (texto && mensaje) {
            texto.textContent = mensaje;
        }

        // Si ya había una espera programada, se descarta para no acumular
        // temporizadores cuando se disparan varias acciones seguidas.
        clearTimeout(temporizador);
        temporizador = setTimeout(function () {
            overlay.classList.add("visible");
        }, RETRASO_MS);
    }

    /**
     * Oculta la pantalla de carga y cancela cualquier aparición pendiente.
     */
    function ocultar() {
        clearTimeout(temporizador);
        overlay.classList.remove("visible");
        if (texto) {
            texto.textContent = "Procesando";
        }
    }

    // ------------------------------------------------------------------
    // 1. Envío de formularios
    //
    // Se escucha en el documento y no en cada formulario, porque los que se
    // agreguen después —por HTMX o por JS— quedarían fuera si se registraran
    // uno por uno al cargar la página.
    // ------------------------------------------------------------------
    document.addEventListener("submit", function (evento) {
        const formulario = evento.target;

        // Un formulario puede desactivar la pantalla agregando data-sin-carga,
        // útil para envíos triviales como el cambio de filtros.
        if (formulario.hasAttribute("data-sin-carga")) return;

        // Los formularios de HTMX los maneja el bloque 3: si se atendieran acá
        // también, la pantalla se mostraría dos veces.
        if (formulario.hasAttribute("hx-post") || formulario.hasAttribute("hx-get")) return;

        // data-mensaje-carga permite personalizar el texto según la operación:
        // "Registrando venta", "Procesando catálogo", etc.
        mostrar(formulario.dataset.mensajeCarga);
    });

    // ------------------------------------------------------------------
    // 2. Navegación mediante enlaces
    // ------------------------------------------------------------------
    document.addEventListener("click", function (evento) {
        const enlace = evento.target.closest("a");

        if (!enlace) return;

        const destino = enlace.getAttribute("href");

        // Se descartan los enlaces que no producen una carga de página:
        // anclas internas, marcadores vacíos, javascript: y los que abren en
        // otra pestaña.
        if (!destino) return;
        if (destino.startsWith("#")) return;
        if (destino.startsWith("javascript:")) return;
        if (enlace.target === "_blank") return;
        if (enlace.hasAttribute("download")) return;
        if (enlace.hasAttribute("data-sin-carga")) return;
        if (enlace.hasAttribute("hx-get") || enlace.hasAttribute("hx-post")) return;

        // Ctrl o Cmd abren en pestaña nueva: la página actual no navega.
        if (evento.ctrlKey || evento.metaKey || evento.shiftKey) return;

        mostrar(enlace.dataset.mensajeCarga);
    });

    // ------------------------------------------------------------------
    // 3. Peticiones de HTMX
    //
    // Los eventos los emite HTMX sobre el documento. Se cubren tanto el final
    // normal como el error, porque si solo se escuchara el primero, una
    // petición fallida dejaría la pantalla de carga colgada para siempre.
    // ------------------------------------------------------------------
    document.body.addEventListener("htmx:beforeRequest", function (evento) {
        const origen = evento.detail.elt;
        if (origen && origen.hasAttribute("data-sin-carga")) return;
        mostrar(origen ? origen.dataset.mensajeCarga : null);
    });

    // Solo la oculta el final de un pedido que la mostró. Los marcados con
    // data-sin-carga (como la consulta del punto de las notificaciones, cada
    // 10 segundos) no la muestran ni la ocultan: si no, su respuesta la
    // ocultaría mientras otra operación sigue en curso (por ejemplo, el
    // recálculo de los precios al modificar la fórmula).
    function ocultarAlTerminar(evento) {
        const origen = evento.detail ? evento.detail.elt : null;
        if (origen && origen.hasAttribute("data-sin-carga")) return;
        ocultar();
    }

    document.body.addEventListener("htmx:afterRequest", ocultarAlTerminar);
    document.body.addEventListener("htmx:responseError", ocultarAlTerminar);
    document.body.addEventListener("htmx:sendError", ocultarAlTerminar);
    document.body.addEventListener("htmx:timeout", ocultarAlTerminar);

    // ------------------------------------------------------------------
    // 4. Ocultado al llegar a la página siguiente
    //
    // pageshow se dispara tanto en una carga normal como cuando el usuario
    // vuelve con el botón "atrás" del navegador. Ese segundo caso es el que
    // importa: al volver atrás, el navegador puede restaurar la página desde su
    // caché con la pantalla de carga todavía visible, dejándola trabada.
    // ------------------------------------------------------------------
    window.addEventListener("pageshow", ocultar);
})();
