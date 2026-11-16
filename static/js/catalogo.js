/* ===========================================================================
   CAMPO DEL CATALOGO DEL PROVEEDOR - Gestion Gama
   ---------------------------------------------------------------------------
   El recuadro para arrastrar el archivo del catalogo o elegirlo, con sus
   cuatro estados: vacio, con el mouse encima o arrastrando, con el archivo
   cargado (nombre, tamano y el boton para quitarlo) y con error.

   El control de la extension y del tamano es solo una ayuda para el usuario:
   el servidor lo vuelve a controlar siempre.

   La ventana la inserta HTMX despues de cargada la pagina: por eso se escucha
   en el documento (delegacion de eventos), como en static/js/password.js.
   =========================================================================== */
(function () {
    const MAXIMO = 5 * 1024 * 1024;

    function zonaDe(elemento) {
        return elemento.closest("[data-zona-catalogo]");
    }

    function tamanoLegible(bytes) {
        if (bytes >= 1024 * 1024) {
            return (bytes / (1024 * 1024)).toFixed(1).replace(".", ",") + " MB";
        }
        return Math.max(1, Math.round(bytes / 1024)) + " KB";
    }

    function mostrarError(zona, mensaje) {
        zona.classList.remove("cargada");
        zona.classList.add("con-error");
        zona.querySelector("[data-error-catalogo]").textContent = mensaje;
        zona.querySelector(".zona-catalogo-campo").value = "";
    }

    function mostrarArchivo(zona, archivo) {
        const extension = archivo.name.split(".").pop().toLowerCase();
        if (extension !== "xlsx" && extension !== "csv") {
            mostrarError(zona, "El archivo debe ser .xlsx o .csv.");
            return;
        }
        if (archivo.size > MAXIMO) {
            mostrarError(zona, "El archivo supera los 5 MB.");
            return;
        }
        zona.classList.remove("con-error");
        zona.classList.add("cargada");
        zona.querySelector("[data-error-catalogo]").textContent = "";
        zona.querySelector("[data-tipo-catalogo]").textContent = extension.toUpperCase();
        zona.querySelector("[data-nombre-catalogo]").textContent = archivo.name;
        zona.querySelector("[data-tamano-catalogo]").textContent = tamanoLegible(archivo.size);
    }

    function vaciar(zona) {
        zona.classList.remove("cargada", "con-error", "arrastrando");
        zona.querySelector(".zona-catalogo-campo").value = "";
        zona.querySelector("[data-error-catalogo]").textContent = "";
    }

    // Un clic en el recuadro abre la ventana para elegir el archivo; el de la X
    // lo quita.
    document.addEventListener("click", function (evento) {
        const quitar = evento.target.closest("[data-quitar-catalogo]");
        if (quitar) {
            evento.preventDefault();
            vaciar(zonaDe(quitar));
            return;
        }
        const zona = zonaDe(evento.target);
        if (zona && !zona.classList.contains("cargada") && !evento.target.matches("input")) {
            zona.querySelector(".zona-catalogo-campo").click();
        }
    });

    document.addEventListener("change", function (evento) {
        if (!evento.target.matches(".zona-catalogo-campo")) return;
        const archivo = evento.target.files[0];
        if (archivo) mostrarArchivo(zonaDe(evento.target), archivo);
    });

    // Arrastrar: el recuadro se marca mientras el archivo esta encima. Si se
    // sueltan varios, se toma solo el primero.
    document.addEventListener("dragover", function (evento) {
        const zona = zonaDe(evento.target);
        if (!zona) return;
        evento.preventDefault();
        zona.classList.add("arrastrando");
    });

    document.addEventListener("dragleave", function (evento) {
        const zona = zonaDe(evento.target);
        if (zona && !zona.contains(evento.relatedTarget)) zona.classList.remove("arrastrando");
    });

    document.addEventListener("drop", function (evento) {
        const zona = zonaDe(evento.target);
        if (!zona) return;
        evento.preventDefault();
        zona.classList.remove("arrastrando");
        const archivo = evento.dataTransfer.files[0];
        if (!archivo) return;
        const transferencia = new DataTransfer();
        transferencia.items.add(archivo);
        const campo = zona.querySelector(".zona-catalogo-campo");
        campo.files = transferencia.files;
        mostrarArchivo(zona, archivo);
    });
})();
