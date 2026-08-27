/* ============================================================================
   TOOLTIP PROPIO — Gestión Gama
   ----------------------------------------------------------------------------
   Guardar como static/js/tooltip.js y cargarlo desde base.html:

       <script src="{% static 'js/tooltip.js' %}" defer></script>

   Muestra aclaraciones con el estilo del sistema en lugar del globo genérico
   del navegador.

   Uso desde cualquier template:

       <span class="ayuda" data-tooltip="Texto de la aclaración">?</span>

   Funciona sobre cualquier elemento con data-tooltip, no solo sobre .ayuda.
   ============================================================================ */

(function () {
    "use strict";

    // Separación entre el elemento y el globo, en píxeles.
    const MARGEN = 8;

    // Distancia mínima al borde de la ventana, para que el globo no quede
    // pegado ni asomando fuera de la pantalla.
    const BORDE = 10;

    let globo = null;

    /**
     * Crea el globo una sola vez y lo deja al final del body.
     *
     * Se usa un único elemento reutilizable en lugar de uno por indicador
     * porque solo puede haber un tooltip visible a la vez, y porque ubicarlo
     * en el body lo saca del alcance del overflow de la tabla, que de otro
     * modo lo recortaría.
     */
    function obtenerGlobo() {
        if (globo) return globo;

        globo = document.createElement("div");
        globo.className = "tooltip-globo";
        globo.setAttribute("role", "tooltip");
        document.body.appendChild(globo);

        return globo;
    }

    /**
     * Ubica el globo respecto del elemento que lo dispara.
     *
     * Se prefiere debajo, que es donde el usuario espera encontrarlo. Si no
     * entra, se pasa arriba: es preferible invertir la posición a dejar el
     * texto cortado contra el borde de la ventana.
     *
     * @param {HTMLElement} disparador  Elemento sobre el que está el mouse.
     */
    function ubicar(disparador) {
        const caja = disparador.getBoundingClientRect();
        const medidas = globo.getBoundingClientRect();

        // ---- Horizontal: centrado sobre el disparador ----
        let izquierda = caja.left + caja.width / 2 - medidas.width / 2;

        // Se corrige si se sale por cualquiera de los dos lados.
        const maximo = window.innerWidth - medidas.width - BORDE;
        izquierda = Math.max(BORDE, Math.min(izquierda, maximo));

        // ---- Vertical: debajo, o arriba si no entra ----
        let arriba = caja.bottom + MARGEN;

        if (arriba + medidas.height > window.innerHeight - BORDE) {
            arriba = caja.top - medidas.height - MARGEN;
        }

        globo.style.left = izquierda + "px";
        globo.style.top = arriba + "px";
    }

    /**
     * Muestra el tooltip de un elemento.
     *
     * @param {HTMLElement} disparador  Elemento con data-tooltip.
     */
    function mostrar(disparador) {
        const texto = disparador.dataset.tooltip;
        if (!texto) return;

        const elemento = obtenerGlobo();
        elemento.textContent = texto;

        // Se hace visible antes de ubicarlo: mientras está oculto no tiene
        // dimensiones medibles, y el cálculo de la posición las necesita.
        elemento.classList.add("visible");
        ubicar(disparador);
    }

    /** Oculta el tooltip visible, si lo hay. */
    function ocultar() {
        if (globo) globo.classList.remove("visible");
    }

    /*
     * Delegación de eventos.
     *
     * Se escucha en el documento y no en cada indicador porque HTMX reemplaza
     * fragmentos enteros de la página: los listeners registrados sobre los
     * elementos originales dejarían de existir, y los insertados después
     * quedarían sin responder.
     *
     * mouseover y mouseout se propagan hacia arriba; mouseenter y mouseleave
     * no, así que no servirían para esta delegación.
     */
    document.addEventListener("mouseover", function (evento) {
        const disparador = evento.target.closest("[data-tooltip]");
        if (disparador) mostrar(disparador);
    });

    document.addEventListener("mouseout", function (evento) {
        if (evento.target.closest("[data-tooltip]")) ocultar();
    });

    /*
     * Accesibilidad: el tooltip también aparece al llegar con el tabulador,
     * para quien no usa mouse.
     */
    document.addEventListener("focusin", function (evento) {
        const disparador = evento.target.closest("[data-tooltip]");
        if (disparador) mostrar(disparador);
    });

    document.addEventListener("focusout", ocultar);

    // Escape cierra el tooltip, convención habitual en cualquier elemento
    // superpuesto.
    document.addEventListener("keydown", function (evento) {
        if (evento.key === "Escape") ocultar();
    });

    /*
     * El globo va posicionado con coordenadas de ventana, que dejan de ser
     * válidas al hacer scroll o redimensionar. En lugar de recalcularlas, se
     * oculta: el usuario ya movió la vista y el tooltip perdió su contexto.
     */
    window.addEventListener("scroll", ocultar, true);
    window.addEventListener("resize", ocultar);
})();
