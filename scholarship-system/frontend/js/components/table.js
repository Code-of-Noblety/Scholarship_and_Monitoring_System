// Tables, plus the shared search box and status filter.

import { onInput, onChange } from "../core/actions.js";
import { esc } from "../utils/dom.js";

/** Cells are ready-made HTML strings, so callers must esc() any raw text. */
export function table(headers, rows, emptyMessage = "No records available.") {
    return `
        <div class="table-wrapper">
            <table>
                <thead>
                    <tr>${headers.map(h => `<th>${esc(h)}</th>`).join("")}</tr>
                </thead>
                <tbody>
                    ${rows.length
                        ? rows.map(row => `<tr>${row.map(cell => `<td>${cell}</td>`).join("")}</tr>`).join("")
                        : `<tr class="empty-row">
                               <td colspan="${headers.length}" class="empty">${esc(emptyMessage)}</td>
                           </tr>`}
                </tbody>
            </table>
            <p class="empty no-match hidden">No records match your search or filter.</p>
        </div>
    `;
}

export const searchBox = () => `
    <input type="search" id="tableSearch" placeholder="Search records..."
        aria-label="Search records" data-input="table:filter">
`;

export const statusFilter = options => `
    <select id="statusFilter" class="filter-select" aria-label="Filter by status"
        data-change="table:filter">
        <option value="">All statuses</option>
        ${options.map(o => `<option>${esc(o)}</option>`).join("")}
    </select>
`;

function applyFilters() {
    const query = (document.getElementById("tableSearch")?.value || "").toLowerCase();
    const status = document.getElementById("statusFilter")?.value || "";
    let visible = 0;

    const rows = document.querySelectorAll("#content tbody tr:not(.empty-row)");

    rows.forEach(row => {
        const matchesText = row.textContent.toLowerCase().includes(query);
        const matchesStatus = !status ||
            [...row.querySelectorAll(".badge")].some(b => b.textContent.trim() === status);

        const show = matchesText && matchesStatus;
        row.style.display = show ? "" : "none";
        if (show) visible++;
    });

    document.querySelector("#content .no-match")
        ?.classList.toggle("hidden", !rows.length || visible > 0);
}

onInput("table:filter", applyFilters);
onChange("table:filter", applyFilters);
