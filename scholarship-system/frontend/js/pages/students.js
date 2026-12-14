import * as studentsApi from "../api/students.js";
import * as requestsApi from "../api/changeRequests.js";
import { onAction, onChange } from "../core/actions.js";
import { state } from "../core/state.js";
import { badge } from "../components/badge.js";
import { field, selectField, textArea } from "../components/form.js";
import { heading, hint, note, panel, smallButton, toolbar } from "../components/layout.js";
import { openModal } from "../components/modal.js";
import { searchBox, table } from "../components/table.js";
import { dateOnly } from "../utils/format.js";
import { esc, $ } from "../utils/dom.js";

let students = [];
let pending = [];

// const FIELD_LABELS = { full_name: "Full name", course_id: "Course", year_level: "Year level" };
const FIELD_LABELS = {
    full_name: "Full name", first_name: "First name", middle_name: "Middle name",
    last_name: "Last name", course_id: "Course", year_level: "Year level",
};

function requestsPanel() {
    if (!pending.length) return "";

    return panel(`
        <p class="fit neutral">Students with an application cannot edit these details themselves.</p>
        ${table(
            ["Student", "Detail", "Current", "Requested", "Reason", "Date", "Action"],
            pending.map(r => [
                esc(r.student.full_name),
                esc(FIELD_LABELS[r.field_name]),
                esc(r.old_value),
                esc(r.new_value),
                esc(r.reason),
                esc(dateOnly(r.requested_at)),
                smallButton("Review", "request:review", { id: r.id }),
            ])
        )}
    `, `Change requests waiting (${pending.length})`);
}

export async function renderStudents() {
    [students, pending] = await Promise.all([
        studentsApi.listStudents().then(r => r.items),
        requestsApi.listChangeRequests("Pending").then(r => r.items),
    ]);

    return `
        ${heading("Student Management", "Official student records. Contact details are edited by the students themselves.")}
        ${requestsPanel()}
        ${panel(`
            ${toolbar(searchBox())}
            ${table(
                ["Student Number", "Name", "Course", "Year", "Email", "Contact", "Status", "Action"],
                students.map(s => [
                    esc(s.student_number) + (s.locked ? " 🔒" : ""),
                    esc(s.full_name),
                    esc(s.course.name),
                    esc(s.year_level),
                    esc(s.email),
                    esc(s.contact_number),
                    badge(s.status),
                    smallButton("Edit", "student:edit", { id: s.id }),
                ])
            )}
        `)}
    `;
}

onAction("student:edit", button => {
    const s = students.find(x => x.id === Number(button.dataset.id));

    openModal({
        title: "Edit Student Record",
        body: `
            ${s.locked ? note("neutral", "🔒 The student number is locked because this student has applications.") : ""}
            <div class="form-grid">
                ${field("Student Number", "student_number", s.student_number, "text",
                    s.locked ? { required: true, readonly: true } : { required: true })}
          
                 ${field("First Name", "first_name", s.first_name)}
                ${field("Middle Name (optional)", "middle_name", s.middle_name ?? "", "text", { required: false })}
                ${field("Last Name", "last_name", s.last_name)}
                ${selectField("Course", "course_id", state.lookups.courses.map(c => [c.id, c.name]), s.course.id)}
                ${selectField("Year Level", "year_level", state.lookups.year_levels, s.year_level)}
                ${selectField("Status", "status", ["Active", "Inactive", "On LOA"], s.status)}
            </div>
            ${s.locked ? `
                <label class="check-label">
                    <input type="checkbox" name="unlock_student_number" data-change="student:unlock">
                    Unlock the student number to correct a genuine mistake
                </label>` : ""}
            ${hint("Email and contact number can only be changed by the student.")}
        `,
        onSubmit: async data => {
            await studentsApi.updateStudent(s.id, {
                student_number: data.get("student_number"),
                full_name: data.get("full_name"),
                course_id: Number(data.get("course_id")),
                year_level: Number(data.get("year_level")),
                status: data.get("status"),
                unlock_student_number: data.get("unlock_student_number") === "on",
            });
            return { message: "Student record updated." };
        },
    });
});

onChange("student:unlock", checkbox => {
    document.querySelector('#modalBody input[name="student_number"]').readOnly = !checkbox.checked;
});

onAction("request:review", button => {
    const r = pending.find(x => x.id === Number(button.dataset.id));

    openModal({
        title: "Review change request",
        submit: "Save Decision",
        body: `
            <p><strong>${esc(r.student.full_name)}</strong> asks to change
               <strong>${esc(FIELD_LABELS[r.field_name])}</strong>:</p>
            <p>${esc(r.old_value)} → <strong>${esc(r.new_value)}</strong></p>
            <p class="fit neutral">Reason: ${esc(r.reason)}</p>
            ${selectField("Decision", "decision", ["Approve", "Reject"], "Approve")}
            ${textArea("Note to the student (required if rejected)", "admin_note")}
        `,
        onSubmit: async data => {
            await requestsApi.decideChangeRequest(r.id, Object.fromEntries(data));
            return { message: "Decision saved." };
        },
    });
});
