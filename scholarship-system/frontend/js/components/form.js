// Labelled form controls. Every one is wrapped in a <div> so it fits the grid.

import { esc } from "../utils/dom.js";

const attributes = extra =>
    Object.entries(extra)
        .filter(([, value]) => value !== false)
        .map(([key, value]) => (value === true ? key : `${key}="${esc(value)}"`))
        .join(" ");

export function field(label, name, value = "", type = "text", extra = { required: true }) {
    return `
        <div>
            <label>${esc(label)}</label>
            <input name="${esc(name)}" type="${esc(type)}" value="${esc(value)}" ${attributes(extra)}>
        </div>
    `;
}

/** options: ["A", "B"]  or  [[value, "Label"], ...] */
export function selectField(label, name, options, selected = "", extra = { required: true }) {
    return `
        <div>
            <label>${esc(label)}</label>
            <select name="${esc(name)}" ${attributes(extra)}>
                ${options.map(option => {
                    const [value, text] = Array.isArray(option) ? option : [option, option];
                    return `<option value="${esc(value)}" ${String(value) === String(selected) ? "selected" : ""}>${esc(text)}</option>`;
                }).join("")}
            </select>
        </div>
    `;
}

export const textArea = (label, name, value = "") => `
    <div>
        <label>${esc(label)}</label>
        <textarea name="${esc(name)}">${esc(value)}</textarea>
    </div>
`;

export const readonlyField = (label, value, locked = false) => `
    <div>
        <label>${esc(label)}${locked ? " 🔒" : ""}</label>
        <input value="${esc(value)}" readonly>
    </div>
`;
