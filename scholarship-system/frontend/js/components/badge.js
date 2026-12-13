import { esc } from "../utils/dom.js";

/** Coloured status pill. The class (e.g. "under-review") picks the colour in CSS. */
export function badge(status) {
    const cssClass = String(status).toLowerCase().replace(/[^a-z]+/g, "-");
    return `<span class="badge ${cssClass}">${esc(status)}</span>`;
}
