import * as academicsApi from "../api/academics.js";
import { listStudents } from "../api/students.js";
import { onAction, onInput } from "../core/actions.js";
import { isAdmin, state } from "../core/state.js";
import { badge } from "../components/badge.js";
import { field, selectField, textArea } from "../components/form.js";
import { actionButton, heading, hint, note, panel, toolbar } from "../components/layout.js";
import { openModal } from "../components/modal.js";
import { searchBox, table } from "../components/table.js";
import { gpa, dateOnly } from "../utils/format.js";
import { esc, $ } from "../utils/dom.js";

function summaryPanel(summary) {
    if (!summary) {
        return panel(note("neutral", "No GPA on record yet. The administrator adds it after each term."), "Your eligibility");
    }
    const programs = summary.qualifies_for;
    return panel(`
        <p>Latest GPA: <strong>${gpa(summary.gpa)}</strong> (${esc(summary.semester)}, ${esc(summary.school_year)})</p>
        ${programs.length
            ? note("ok", "✔ You currently qualify for: " + programs.join(", "))
            : note("bad", "✖ Your GPA does not meet any open program right now.")}
        ${hint("Lower is better. 1.00 is the highest grade.")}
    `, "Your eligibility");
}

export async function renderAcademics() {
    const { items, summary } = await academicsApi.listRecords();
    const admin = isAdmin();

    return `
        ${heading(admin ? "Academic Monitoring" : "Academic Records",
            admin ? "Record each student's GPA per term. Eligibility is worked out automatically."
                  : "Your GPA per term and the programs it qualifies for.")}

        ${admin ? "" : summaryPanel(summary)}

        ${panel(`
            ${toolbar(searchBox(), admin ? actionButton("+ Add Academic Record", "record:add") : "")}
            ${table(
                ["Student", "School Year", "Semester", "GPA", "Eligibility", "Qualifies for", "Remarks"],
                items.map(r => [
                    esc(r.student.full_name),
                    esc(r.school_year),
                    esc(r.semester),
                    gpa(r.gpa),
                    badge(r.eligibility),
                    esc(r.qualifies_for.join(", ") || "—"),
                    esc(r.remarks || "—"),
                ])
            )}
        `)}
    `;
}

onAction("record:add", async () => {
    const students = (await listStudents()).items;

    openModal({
        title: "Add Academic Record",
        submit: "Save Record",
        body: `
            ${selectField("Student", "student_id", students.map(s => [s.id, `${s.full_name} (${s.student_number})`]))}
            <div class="form-grid">
                ${field("School Year", "school_year", "", "text", { required: true, placeholder: "2026-2027", pattern: "\\d{4}-\\d{4}" })}
                ${selectField("Semester", "semester", state.lookups.semesters)}
            </div>
            ${field("GPA", "gpa", "", "number", { required: true, min: 1, max: 5, step: 0.01, "data-input": "record:preview" })}
            ${hint("Lower is better. 1.00 is the highest grade.")}
            <div id="gpaPreview">${note("neutral", "Type a GPA to see which programs it qualifies for.")}</div>
            ${textArea("Remarks", "remarks")}
        `,
        onSubmit: async data => {
            await academicsApi.addRecord(Object.fromEntries(data));
            return { message: "Academic record added." };
        },
    });
});

let previewTicket = 0;

onInput("record:preview", async input => {
    const ticket = ++previewTicket;
    const value = Number(input.value);

    if (!(value >= 1 && value <= 5)) {
        $("gpaPreview").innerHTML = note("neutral", "Enter a GPA between 1.00 and 5.00.");
        return;
    }

    const { qualifies_for: names } = await academicsApi.previewEligibility(value);
    if (ticket !== previewTicket || !$("gpaPreview")) return;      // a newer keystroke won

    $("gpaPreview").innerHTML = names.length
        ? note("ok", "✔ Qualifies for: " + names.join(", "))
        : note("bad", "✖ Does not qualify for any open program.");
});
