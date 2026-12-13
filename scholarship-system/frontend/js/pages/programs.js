import * as programsApi from "../api/programs.js";
import { applyForProgram } from "../api/applications.js";
import { myDocuments, uploadDocuments } from "../api/documents.js";
import { onAction } from "../core/actions.js";
import { isAdmin, myStudent, state } from "../core/state.js";
import { badge } from "../components/badge.js";
import { field, selectField, textArea } from "../components/form.js";
import { actionButton, heading, hint } from "../components/layout.js";
import { openModal } from "../components/modal.js";
import { chosenFiles, hasFiles, uploadRow } from "../components/uploadRows.js";
import { gpa, applicationCode, dateOnly } from "../utils/format.js";
import { esc } from "../utils/dom.js";

let programs = [];

const names = program => program.requirements.map(r => r.name).join(", ");

function fitLine(program) {
    const { state: fit, gpa: latest } = program.fit;
    const need = gpa(program.min_gpa);

    if (fit === "none") return `<p class="fit neutral">No GPA on record yet. The administrator will add it.</p>`;
    if (fit === "ok") return `<p class="fit ok">✔ Your GPA ${gpa(latest)} meets the ${need} requirement.</p>`;
    return `<p class="fit bad">✖ Your GPA ${gpa(latest)} does not meet the ${need} requirement.</p>`;
}

function studentAction(program) {
    if (program.application) {
        return `<p class="fit neutral">Applied: ${applicationCode(program.application.id)} · ${esc(program.application.status)}</p>`;
    }
    if (program.fit.state === "bad") return "";
    return actionButton("Apply", "program:apply", { id: program.id });
}

function card(program) {
    return `
        <div class="program-card">
            ${badge(program.status)}
            <h3>${esc(program.name)}</h3>
            <p>${esc(program.description)}</p>
            <p>
                GPA Requirement: <strong>${gpa(program.min_gpa)}</strong> or better
                ${hint("Lower is better. 1.00 is the highest grade.")}
            </p>
            <p>Documents needed: <strong>${esc(names(program))}</strong></p>
            ${isAdmin() ? actionButton("Edit", "program:edit", { id: program.id })
                        : fitLine(program) + studentAction(program)}
        </div>
    `;
}

export async function renderPrograms() {
    programs = (await programsApi.listPrograms()).items;
    const admin = isAdmin();

    return `
        ${heading("Scholarship Programs", admin
            ? "Manage scholarship programs, GPA requirements and required documents."
            : "Pick a program. Each card shows what you need and whether your GPA qualifies.")}

        ${admin ? `<div class="toolbar">${actionButton("+ Add Scholarship Program", "program:edit")}</div>` : ""}

        <div class="program-grid">${programs.map(card).join("")}</div>
        ${programs.length ? "" : '<div class="empty">No programs available right now.</div>'}
    `;
}

// ------------------------------------------------------------ admin: add/edit

onAction("program:edit", button => {
    const program = programs.find(p => p.id === Number(button.dataset.id));
    const required = new Set((program?.requirements ?? []).map(r => r.id));

    openModal({
        title: program ? "Edit Program" : "Add Program",
        body: `
            ${field("Program Name", "name", program?.name)}
            ${textArea("Description", "description", program?.description)}
            ${field("GPA Requirement", "min_gpa", program?.min_gpa ?? 1.75, "number",
                { required: true, min: 1, max: 5, step: 0.01 })}
            ${hint("Lower is better. A student qualifies when their GPA is this number or lower.")}

            <label>Required documents</label>
            <div class="checkbox-grid">
                ${state.lookups.document_types.map(t => `
                    <label class="check-label">
                        <input type="checkbox" name="requirement" value="${t.id}"
                            ${required.has(t.id) ? "checked" : ""}> ${esc(t.name)}
                    </label>`).join("")}
            </div>

            ${selectField("Status", "status", ["Active", "Inactive"], program?.status ?? "Active")}
            ${hint("Inactive programs are hidden from students.")}
        `,
        onSubmit: async data => {
            const body = {
                name: data.get("name"),
                description: data.get("description"),
                min_gpa: data.get("min_gpa"),
                status: data.get("status"),
                requirement_ids: data.getAll("requirement").map(Number),
            };
            program ? await programsApi.updateProgram(program.id, body)
                    : await programsApi.createProgram(body);
            return { message: program ? "Program updated." : "Program added." };
        },
    });
});

// ------------------------------------------------------------ student: apply

onAction("program:apply", async button => {
    const program = programs.find(p => p.id === Number(button.dataset.id));
    const mine = (await myDocuments()).items;
    const rows = program.requirements.map(r => mine.find(m => m.document_type.id === r.id));

    openModal({
        title: "Apply for " + program.name,
        submit: "Submit Application",
        body: `
            <p>${esc(program.description)}</p>
            ${fitLine(program)}

            <div class="form-grid">
                <div><label>Applicant Name</label><input value="${esc(myStudent().full_name)}" readonly></div>
                <div><label>Application Date</label><input value="${dateOnly(new Date().toISOString())}" readonly></div>
            </div>

            <h4 class="modal-subtitle">Your documents</h4>
            ${rows.map(row => uploadRow(row, "apply")).join("")}
            ${hint("Documents you already uploaded are reused automatically. You can upload the missing ones now, or add them later in My Documents. The application can only be approved once each one is verified.")}

            <label class="check-label">
                <input type="checkbox" required> I confirm that my student information is correct.
            </label>
        `,
        onSubmit: async data => {
            const files = chosenFiles(data);

            // Upload first: if a file is rejected, no application is created.
            if (hasFiles(files)) await uploadDocuments(files);

            const application = await applyForProgram(program.id);
            const step = application.next_step;

            return step.gap
                ? { message: `Application submitted! Next step: ${step.text}.`, goTo: "documents" }
                : { message: "Application submitted! " + step.text, goTo: "applications" };
        },
    });
});
