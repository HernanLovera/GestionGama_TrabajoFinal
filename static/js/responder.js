/* ============================================================================
   PAGINA DE LA RESPUESTA DEL PROVEEDOR — Gestión Gama
   ----------------------------------------------------------------------------
   Solo muestra: al marcar "Sí" o "No" en un producto, habilita o bloquea su
   precio unitario; al cambiar un precio, actualiza el total de su fila
   (precio unitario × cantidad solicitada) y el total de la respuesta (la suma
   de las filas marcadas "Sí"), sin consultar al servidor.

   El servidor nunca recibe estos totales: los calcula siempre él. El cálculo
   se hace en centavos y con números enteros, para que no aparezcan errores de
   redondeo. Una fila sin "Sí", o con un precio que no se puede leer, muestra
   "—" y no suma.

   La cantidad solicitada se lee de data-cantidad de la fila, que arma el
   servidor. Los totales se escriben como texto (textContent), nunca como
   HTML.

   Los eventos se escuchan en el documento: la tabla la reemplaza HTMX cuando
   el servidor la devuelve con errores.
   ============================================================================ */

(function () {
    "use strict";

    /** Un precio escrito con punto decimal, en centavos; null si no se puede leer o no es mayor a 0. */
    function centavos(texto) {
        const limpio = String(texto || "").trim();
        if (!/^\d+(\.\d{1,2})?$/.test(limpio)) return null;
        const [enteros, decimales = ""] = limpio.split(".");
        const valor = Number(enteros) * 100 + Number((decimales + "00").slice(0, 2));
        return valor > 0 ? valor : null;
    }

    /** Un importe en centavos como se lee en la Argentina: $ 2.240,00. */
    function pesos(valor) {
        const enteros = Math.floor(valor / 100)
            .toString()
            .replace(/\B(?=(\d{3})+(?!\d))/g, ".");
        const resto = String(valor % 100).padStart(2, "0");
        return "$ " + enteros + "," + resto;
    }

    /** Bloquea los precios de las filas sin "Sí" y actualiza todos los totales. */
    function actualizar() {
        let total = 0;
        document.querySelectorAll(".respuesta-fila").forEach(function (fila) {
            const disponible = fila.querySelector(".respuesta-si").checked;
            const precio = fila.querySelector(".respuesta-precio");
            precio.disabled = !disponible;
            const unitario = disponible ? centavos(precio.value) : null;
            const celda = fila.querySelector(".respuesta-total-fila");
            if (unitario === null) {
                celda.textContent = "—";
                return;
            }
            const totalFila = unitario * Number(fila.dataset.cantidad);
            celda.textContent = pesos(totalFila);
            total += totalFila;
        });
        const totalRespuesta = document.getElementById("respuesta-total");
        if (totalRespuesta) totalRespuesta.textContent = pesos(total);
    }

    document.addEventListener("input", function (evento) {
        if (evento.target.closest(".respuesta-fila")) actualizar();
    });
    document.addEventListener("change", function (evento) {
        if (evento.target.closest(".respuesta-fila")) actualizar();
    });
    document.addEventListener("htmx:afterSwap", actualizar);
    document.addEventListener("DOMContentLoaded", actualizar);
})();
