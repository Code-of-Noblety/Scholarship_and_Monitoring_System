import { $ } from "../utils/dom.js";

let timer;

/** Short message in the corner. Longer messages stay a little longer. */
export function notify(message) {
    if (!message) return;

    $("toast").textContent = message;
    $("toast").classList.remove("hidden");

    clearTimeout(timer);
    timer = setTimeout(() => $("toast").classList.add("hidden"), 3000 + message.length * 40);
}
