// "✔ Verified / ⏳ Waiting / ✖ Rejected / ○ Missing" lists.

import { esc } from "../utils/dom.js";

const STATES = {
    verified: ["ok", "✔", "Verified"],
    pending:  ["wait", "⏳", "Waiting for verification"],
    rejected: ["bad", "✖", "Rejected. Upload a new file"],
    missing:  ["bad", "○", "Not uploaded yet"],
};

/** progress = {verified: [names], pending: [...], rejected: [...], missing: [...]} */
export function requirementChecklist(progress) {
    const rows = Object.entries(STATES).flatMap(([key, [kind, icon, text]]) =>
        progress[key].map(name => `
            <li class="check-row ${kind}">
                <span>${icon}</span> ${esc(name)}
                <small>${text}</small>
            </li>`)
    );

    return `<ul class="checklist">${rows.join("")}</ul>`;
}

/** One line summary of what an open application still needs. */
export function readinessState(application) {
    const p = application.documents;
    const open = ["Submitted", "Under Review"].includes(application.status);

    if (!open) return ["", "•", application.status];

    const gaps = [...p.missing, ...p.rejected];
    if (gaps.length) return ["bad", "○", "Needs " + gaps.join(", ")];
    if (p.pending.length) return ["wait", "⏳", "Documents waiting for verification"];
    return ["ok", "✔", "All documents verified. Waiting for a decision"];
}
