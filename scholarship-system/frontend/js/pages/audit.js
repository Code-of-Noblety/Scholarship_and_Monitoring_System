import { listAudit } from "../api/audit.js";
import { heading, panel, toolbar } from "../components/layout.js";
import { searchBox, table } from "../components/table.js";
import { dateTime } from "../utils/format.js";
import { esc } from "../utils/dom.js";

export async function renderAudit() {
    const { items } = await listAudit();

    return `
        ${heading("Audit Log", "A record of who changed what and when. Showing the latest 200 entries.")}
        ${panel(`
            ${toolbar(searchBox())}
            ${table(
                ["When", "User", "Action", "Details"],
                items.map(a => [
                    esc(dateTime(a.created_at)),
                    esc(a.username),
                    esc(a.action),
                    `<span class="wrap">${esc(a.details)}</span>`,
                ]),
                "Nothing has been recorded yet."
            )}
        `)}
    `;
}
