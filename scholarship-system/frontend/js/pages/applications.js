import * as applicationsApi from "../api/applications.js";
import { documentFileUrl } from "../api/documents.js";
import { onAction } from "../core/actions.js";
import { isAdmin } from "../core/state.js";
import { APPLICATION_STATUSES } from "../config.js";
import { badge } from "../components/badge.js";
import { requirementChecklist } from "../components/checklist.js";
import { selectField, textArea } from "../components/form.js";
import { heading, hint, panel, smallButton, toolbar } from "../components/layout.js";
import { openModal } from "../components/modal.js";
import { searchBox, statusFilter, table } from "../components/table.js";
import { applicationCode, dateOnly, gpa } from "../utils/format.js";
import { esc } from "../utils/dom.js";

const VERIFICATION = ["Pending", "Verified", "Rejected"];

function studentRow(a) {
    const step = a.next_step;
    return [
        applicationCode(a.id),
        esc(a.program.name),
        esc(dateOnly(a.applied_at)),
        badge(a.status),
        `${esc(step.text)}${a.admin_remarks ? `<br><small class="hint">Remarks: ${esc(a.admin_remarks)}</small>` : ""}`,
        smallButton(step.gap ? "Go to documents" : "View", "nav:go", { page: step.page }),
    ];
}

function adminRow(a) {
    return [
        applicationCode(a.id),
        esc(a.student.full_name),
        esc(a.program.name),
        esc(dateOnly(a.applied_at)),
        badge(a.status),
        smallButton("Review", "application:review", { id: a.id }),
    ];
}

export async function renderApplications() {
    const { items } = await applicationsApi.listApplications();
    const admin = isAdmin();

    return `
        ${heading(admin ? "Applications" : "My Applications", admin
            ? "Review applications, verify documents and make decisions."
            : "Track every application and what to do next.")}
        ${panel(`
            ${toolbar(searchBox() + (admin ? statusFilter(APPLICATION_STATUSES) : ""))}
            ${table(
                admin
                    ? ["Application ID", "Student", "Program", "Date", "Status", "Action"]
                    : ["Application ID", "Program", "Date", "Status", "Next step", "Action"],
                items.map(admin ? adminRow : studentRow),
                "No applications yet."
            )}
        `)}
    `;
}

// ------------------------------------------------------------ admin review

function gpaLine({ latest, required, state }) {
    if (latest === null) return `<p class="fit neutral">No GPA on record for this student yet. Add one in Academic Monitoring.</p>`;
    return state === "ok"
        ? `<p class="fit ok">✔ Latest GPA ${gpa(latest)} meets the ${gpa(required)} requirement.</p>`
        : `<p class="fit bad">✖ Latest GPA ${gpa(latest)} does not meet the ${gpa(required)} requirement.</p>`;
}

function documentReview({ document }) {
    return `
        <div class="doc-review">
            <div>
                <strong>${esc(document.document_type.name)}</strong>
                <small>${esc(document.file_name)}</small>
                <a class="small-btn" href="${documentFileUrl(document.id)}" target="_blank" rel="noopener">View file</a>
            </div>
            <select name="doc_${document.id}" aria-label="Verification status">
                ${VERIFICATION.map(s => `<option ${s === document.verification_status ? "selected" : ""}>${s}</option>`).join("")}
            </select>
            <input name="note_${document.id}" placeholder="Note to the student (required if rejected)"
                value="${esc(document.remarks || "")}">
        </div>
    `;
}

onAction("application:review", async button => {
    const app = await applicationsApi.getApplication(button.dataset.id);
    const uploaded = app.requirements.filter(r => r.document);

    openModal({
        title: "Review Application",
        submit: "Save Review",
        body: `
            <p><strong>${esc(app.student.full_name)}</strong> · ${esc(app.program.name)} · ${applicationCode(app.id)}</p>
            ${gpaLine(app.gpa)}

            <h4 class="modal-subtitle">Requirements checklist</h4>
            ${requirementChecklist(app.documents)}

            <h4 class="modal-subtitle">Documents (verify them here)</h4>
            ${hint("These belong to the student and are shared by all of their applications, so each one only needs verifying once.")}
            ${uploaded.length ? uploaded.map(documentReview).join("")
                : `<p class="fit neutral">The student has not uploaded any documents yet.</p>`}

            <h4 class="modal-subtitle">Decision</h4>
            ${selectField("Application Status", "status", APPLICATION_STATUSES, app.status)}
            ${textArea("Administrator Remarks (the student can read this)", "admin_remarks", app.admin_remarks || "")}
        `,
        onSubmit: async data => {
            await applicationsApi.reviewApplication(app.id, {
                status: data.get("status"),
                admin_remarks: data.get("admin_remarks"),
                documents: uploaded.map(({ document }) => ({
                    document_id: document.id,
                    verification_status: data.get(`doc_${document.id}`),
                    remarks: data.get(`note_${document.id}`),
                })),
            });
            return { message: "Review saved." };
        },
    });
});
