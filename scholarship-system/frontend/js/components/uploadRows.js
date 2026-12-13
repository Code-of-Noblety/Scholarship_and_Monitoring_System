// The "choose a file for each document" rows, shared by the Upload window
// (My Documents) and the Apply window (programs page).

import { esc } from "../utils/dom.js";

/**
 * row = { document_type: {id, name}, document: {...} | null }  (from /api/documents/mine)
 * mode "upload": always show a file box.
 * mode "apply":  only show one when the document is not already on file.
 */
export function uploadRow(row, mode) {
    const type = row.document_type;
    const doc = row.document;

    const [kind, state] = !doc ? ["bad", "○ Not uploaded yet"]
        : doc.verification_status === "Verified" ? ["ok", "✔ Verified"]
        : doc.verification_status === "Pending" ? ["wait", "⏳ Waiting for verification"]
        : ["bad", "✖ Rejected" + (doc.remarks ? ": " + doc.remarks : "")];

    const onFile = doc && doc.verification_status !== "Rejected";
    const showInput = mode === "upload" || !onFile;

    const note = mode === "apply" && onFile
        ? "Already on file. It will be reused, so no upload is needed."
        : mode === "upload" && onFile
            ? "Choosing a new file replaces this one, and it will need to be verified again."
            : "";

    return `
        <div class="upload-row ${kind}">
            <div>
                <strong>${esc(type.name)}</strong>
                <small>${esc(state)}</small>
                ${note ? `<small>${esc(note)}</small>` : ""}
            </div>

            ${showInput ? `
                <input type="file" name="file_${type.id}"
                    accept=".pdf,.jpg,.jpeg,.png"
                    aria-label="File for ${esc(type.name)}">
            ` : ""}
        </div>
    `;
}

/** Keeps only the file fields where a file was actually chosen. */
export function chosenFiles(formData) {
    const files = new FormData();

    for (const [key, value] of formData.entries()) {
        if (key.startsWith("file_") && value instanceof File && value.size > 0) {
            files.append(key, value);
        }
    }

    return files;
}

export const hasFiles = files => [...files.keys()].length > 0;
