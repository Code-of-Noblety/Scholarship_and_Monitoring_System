// Small building blocks for page markup.

import { esc } from "../utils/dom.js";

export const heading = (title, description) => `
    <div class="page-heading">
        <h2>${esc(title)}</h2>
        <p>${esc(description)}</p>
    </div>
`;

export const stat = (label, value) => `
    <div class="stat-card">
        <p>${esc(label)}</p>
        <h2>${esc(value)}</h2>
    </div>
`;

export const panel = (content, title = "") => `
    <div class="panel">
        ${title ? `<h3>${esc(title)}</h3>` : ""}
        ${content}
    </div>
`;

/** Left side (search / filters) and optional right side (a button). */
export const toolbar = (left, right = "") => `
    <div class="toolbar">
        <div class="toolbar-group">${left}</div>
        ${right}
    </div>
`;

export const actionButton = (label, action, data = {}) => `
    <button type="button" class="action-btn" data-action="${action}"
        ${dataAttributes(data)}>${esc(label)}</button>
`;

export const smallButton = (label, action, data = {}) => `
    <button type="button" class="small-btn" data-action="${action}"
        ${dataAttributes(data)}>${esc(label)}</button>
`;

export const hint = text => `<small class="hint">${esc(text)}</small>`;

/** Coloured note: kind is "ok", "bad" or "neutral". */
export const note = (kind, text) => `<p class="fit ${kind}">${esc(text)}</p>`;

export function dataAttributes(data) {
    return Object.entries(data)
        .map(([key, value]) => `data-${key}="${esc(value)}"`)
        .join(" ");
}
