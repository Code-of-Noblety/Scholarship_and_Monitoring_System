// Small DOM helpers used everywhere.

export const $ = id => document.getElementById(id);

const ESCAPES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };

/** Escape text before putting it inside an HTML string (prevents XSS). */
export function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, ch => ESCAPES[ch]);
}
