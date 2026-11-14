/* ============================================================================
   PAGINA DE RESERVA DEL CLIENTE — Gestión Gama
   ----------------------------------------------------------------------------
   Solo muestra: al marcar o desmarcar la casilla de un producto, habilita o
   bloquea su cantidad; al cambiar una cantidad, actualiza el total de su fila
   y el de la reserva, sin consultar al servidor.

   El servidor nunca recibe estos totales: los calcula siempre él. Por eso el
   cálculo es el mismo que el de la reserva, en centavos y con números
   enteros (para que no aparezcan errores de redondeo):
     - subtotal = precio × cantidad, redondeado a centavos (la mitad sube);
     - descuento = subtotal × porcentaje / 100, redondeado igual;
     - total = subtotal − descuento;
   y en un descuento por expiración, por cada lote, desde el que vence primero
   (data-lotes de la fila, con las unidades de cada lote).

   El precio y el porcentaje se leen de los campos ocultos de la fila, que
   arma el servidor. Los totales se escriben como texto (textContent), nunca
   como HTML.

   Los eventos se escuchan en el documento: la tabla la reemplaza HTMX cuando
   el servidor la devuelve con errores.
   ============================================================================ */

(function () {
    "use strict";

    /** Un número escrito con punto decimal, en centésimos; null si no se puede leer. */
    function centesimos(texto) {
        const limpio = String(texto || "").trim();
        if (!/^\d+(\.\d{1,2})?$/.test(limpio)) return null;
        const [enteros, decimales = ""] = limpio.split(".");
        return Number(enteros) * 100 + Number((decimales + "00").slice(0, 2));
    }

    /** Divide y redondea a entero, la mitad hacia arriba (los valores son positivos). */
    function dividir(valor, divisor) {
        return Math.floor((valor * 2 + divisor) / (divisor * 2));
    }

    /** El total de una parte, en centavos: precio en centavos, cantidad en centésimos. */
    function totalDeLaParte(precio, cantidad, porcentaje) {
        const subtotal = dividir(precio * cantidad, 100);
        const descuento = dividir(subtotal * porcentaje, 100);
        return subtotal - descuento;
    }

    /** Un importe en centavos como se lee en la Argentina: $2.240,00. */
    function pesos(centavos) {
        const enteros = Math.floor(centavos / 100)
            .toString()
            .replace(/\B(?=(\d{3})+(?!\d))/g, ".");
        const resto = String(centavos % 100).padStart(2, "0");
        return "$" + enteros + "," + resto;
    }

    /** El total de la fila para su cantidad, en centavos (0 si no se puede leer). */
    function totalDeLaFila(fila) {
        const precio = centesimos(fila.querySelector(".reserva-precio").value);
        const porcentaje = Number(fila.querySelector(".reserva-porcentaje").value);
        const cantidad = centesimos(fila.querySelector(".reserva-cantidad").value);
        if (precio === null || !cantidad) return 0;

        const lotes = (fila.dataset.lotes || "")
            .split(" ")
            .filter(Boolean)
            .map(centesimos);
        if (!lotes.length) return totalDeLaParte(precio, cantidad, porcentaje);

        let total = 0;
        let resto = cantidad;
        for (const unidades of lotes) {
            if (resto <= 0 || unidades === null) break;
            const parte = Math.min(resto, unidades);
            total += totalDeLaParte(precio, parte, porcentaje);
            resto -= parte;
        }
        return total;
    }

    /** Habilita la cantidad de las filas marcadas y actualiza todos los totales. */
    function actualizar() {
        let total = 0;
        document.querySelectorAll(".reserva-fila").forEach(function (fila) {
            const marcada = fila.querySelector(".reserva-casilla").checked;
            fila.querySelector(".reserva-cantidad").disabled = !marcada;
            const totalFila = totalDeLaFila(fila);
            fila.querySelector(".reserva-total-fila").textContent = pesos(totalFila);
            if (marcada) total += totalFila;
        });
        const totalReserva = document.getElementById("reserva-total");
        if (totalReserva) totalReserva.textContent = pesos(total);
    }

    document.addEventListener("input", function (evento) {
        if (evento.target.closest(".reserva-fila")) actualizar();
    });
    document.addEventListener("change", function (evento) {
        if (evento.target.closest(".reserva-fila")) actualizar();
    });
    document.addEventListener("htmx:afterSwap", actualizar);
    document.addEventListener("DOMContentLoaded", actualizar);
})();
