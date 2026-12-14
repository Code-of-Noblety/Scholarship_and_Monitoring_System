// import * as studentsApi from "../api/students.js";
// import * as requestsApi from "../api/changeRequests.js";
// import { onAction, onChange, onSubmit } from "../core/actions.js";
// import { state } from "../core/state.js";
// import { badge } from "../components/badge.js";
// import { field, readonlyField, selectField, textArea } from "../components/form.js";
// import { heading, hint, panel } from "../components/layout.js";
// import { openModal } from "../components/modal.js";
// import { table } from "../components/table.js";
// import { notify } from "../components/toast.js";
// import { refresh } from "../core/events.js";
// import { dateOnly } from "../utils/format.js";
// import { esc, $ } from "../utils/dom.js";

// let student = null;

// const courseOptions = () => state.lookups.courses.map(c => [c.id, c.name]);
// const yearOptions = () => state.lookups.year_levels;

// function lockNotice() {
//     return `
//         <p class="fit neutral">
//             🔒 Your name, course and year level are locked because you have a
//             scholarship application, so the details the administrator reviewed
//             cannot change quietly. You can still edit your contact details.
//             To fix a locked detail, use <strong>Request a change</strong>.
//         </p>
//     `;
// }

// function requestsTable(requests) {
//     const labels = { full_name: "Full name", course_id: "Course", year_level: "Year level" };

//     return table(
//         ["Detail", "Current", "Requested", "Reason", "Status", "Admin note"],
//         requests.map(r => [
//             esc(labels[r.field_name]),
//             esc(r.old_value),
//             esc(r.new_value),
//             esc(r.reason),
//             badge(r.status),
//             esc(r.admin_note || "—"),
//         ]),
//         "You have not requested any changes."
//     );
// }

// export async function renderProfile() {
//     const [profile, requests] = await Promise.all([
//         studentsApi.getMyProfile(),
//         requestsApi.listChangeRequests(),
//     ]);
//     student = profile;
//     const locked = profile.locked;

//     return `
//         ${heading("My Profile", "Keep your contact details up to date.")}

//         <div class="panel">
//             <h3>Student Information</h3>
//             ${locked ? lockNotice() : ""}

//             <form data-submit="profile:save">
//                 <div class="form-grid">
//                     <div>
//                         <label>Student Number 🔒</label>
//                         <input value="${esc(profile.student_number)}" readonly>
//                         ${hint("Contact the administrator to change this.")}
//                     </div>

//                     ${locked ? readonlyField("Full Name", profile.full_name)
//                              : field("Full Name", "full_name", profile.full_name)}
//                     ${locked ? readonlyField("Course", profile.course.name)
//                              : selectField("Course", "course_id", courseOptions(), profile.course.id)}
//                     ${locked ? readonlyField("Year Level", profile.year_level)
//                              : selectField("Year Level", "year_level", yearOptions(), profile.year_level)}

//                     ${field("Email", "email", profile.email, "email")}
//                     ${field("Contact Number", "contact_number", profile.contact_number)}
//                 </div>

//                 <p style="margin-top:20px">Student Status: ${badge(profile.status)}</p>

//                 <div class="form-actions">
//                     <button class="primary-btn">${locked ? "Save Contact Details" : "Save Changes"}</button>
//                     ${locked ? `<button type="button" class="action-btn" data-action="change:open">Request a change</button>` : ""}
//                 </div>
//             </form>
//         </div>

//         ${panel(requestsTable(requests.items), "My change requests")}
//     `;
// }

// onSubmit("profile:save", async form => {
//     const data = Object.fromEntries(new FormData(form));
//     if (data.course_id) data.course_id = Number(data.course_id);
//     if (data.year_level) data.year_level = Number(data.year_level);

//     await studentsApi.updateMyProfile(data);
//     notify("Profile saved.");
//     refresh();
// });

// // ------------------------------------------------------------ change request

// function valueControl(fieldName) {
//     if (fieldName === "course_id") return selectField("New course", "new_value", courseOptions(), student.course.id);
//     if (fieldName === "year_level") return selectField("New year level", "new_value", yearOptions(), student.year_level);
//     return field("New full name", "new_value", student.full_name);
// }

// onAction("change:open", () => openModal({
//     title: "Request a change",
//     submit: "Send Request",
//     body: `
//         <p>The administrator will review your request. Your details change only after it is approved.</p>
//         ${selectField("What needs to change?", "field_name", [
//             ["full_name", "Full name"], ["course_id", "Course"], ["year_level", "Year level"],
//         ], "full_name", { required: true, "data-change": "change:field" })}
//         <div id="changeValueBox">${valueControl("full_name")}</div>
//         ${textArea("Reason (required)", "reason")}
//     `,
//     onSubmit: async data => {
//         await requestsApi.createChangeRequest({
//             field_name: data.get("field_name"),
//             new_value: data.get("new_value"),
//             reason: data.get("reason"),
//         });
//         return { message: "Request sent to the administrator." };
//     },
// }));

// onChange("change:field", select => {
//     $("changeValueBox").innerHTML = valueControl(select.value);
// });


import * as studentsApi from "../api/students.js";
import * as requestsApi from "../api/changeRequests.js";
import { onAction, onChange, onSubmit } from "../core/actions.js";
import { state } from "../core/state.js";
import { showName } from "../core/session.js";
import { badge } from "../components/badge.js";
import { field, readonlyField, selectField, textArea } from "../components/form.js";
import { heading, hint, panel } from "../components/layout.js";
import { openModal } from "../components/modal.js";
import { table } from "../components/table.js";
import { notify } from "../components/toast.js";
import { refresh } from "../core/events.js";
import { dateOnly } from "../utils/format.js";
import { esc, $ } from "../utils/dom.js";

let student = null;

const NAME_LABELS = { first_name: "First name", middle_name: "Middle name", last_name: "Last name" };

const courseOptions = () => state.lookups.courses.map(c => [c.id, c.name]);
const yearOptions = () => state.lookups.year_levels;

function nameFields(profile, locked) {
    if (locked) {
        return readonlyField("First Name", profile.first_name)
             + readonlyField("Middle Name (optional)", profile.middle_name ?? "—")
             + readonlyField("Last Name", profile.last_name);
    }
    return field("First Name", "first_name", profile.first_name)
         + field("Middle Name (optional)", "middle_name", profile.middle_name ?? "", "text", { required: false })
         + field("Last Name", "last_name", profile.last_name);
}

function lockNotice() {
    return `
        <p class="fit neutral">
            🔒 Your name, course and year level are locked because you have a
            scholarship application, so the details the administrator reviewed
            cannot change quietly. You can still edit your contact details.
            To fix a locked detail, use <strong>Request a change</strong>.
        </p>
    `;
}

function requestsTable(requests) {
    const labels = { ...NAME_LABELS, full_name: "Full name", course_id: "Course", year_level: "Year level" };

    return table(
        ["Detail", "Current", "Requested", "Reason", "Status", "Admin note"],
        requests.map(r => [
            esc(labels[r.field_name]),
            esc(r.old_value),
            esc(r.new_value),
            esc(r.reason),
            badge(r.status),
            esc(r.admin_note || "—"),
        ]),
        "You have not requested any changes."
    );
}

export async function renderProfile() {
    const [profile, requests] = await Promise.all([
        studentsApi.getMyProfile(),
        requestsApi.listChangeRequests(),
    ]);
    student = profile;
    const locked = profile.locked;

    return `
        ${heading("My Profile", "Keep your contact details up to date.")}

        <div class="panel">
            <h3>Student Information</h3>
            ${locked ? lockNotice() : ""}

            <form data-submit="profile:save">
                <div class="form-grid">
                    <div>
                        <label>Student Number 🔒</label>
                        <input value="${esc(profile.student_number)}" readonly>
                        ${hint("Contact the administrator to change this.")}
                    </div>

                    ${nameFields(profile, locked)}
                    ${locked ? readonlyField("Course", profile.course.name)
                             : selectField("Course", "course_id", courseOptions(), profile.course.id)}
                    ${locked ? readonlyField("Year Level", profile.year_level)
                             : selectField("Year Level", "year_level", yearOptions(), profile.year_level)}

                    ${field("Email", "email", profile.email, "email")}
                    ${field("Contact Number", "contact_number", profile.contact_number)}
                </div>

                <p style="margin-top:20px">Student Status: ${badge(profile.status)}</p>

                <div class="form-actions">
                    <button class="primary-btn">${locked ? "Save Contact Details" : "Save Changes"}</button>
                    ${locked ? `<button type="button" class="action-btn" data-action="change:open">Request a change</button>` : ""}
                </div>
            </form>
        </div>

        ${panel(requestsTable(requests.items), "My change requests")}
    `;
}

onSubmit("profile:save", async form => {
    const data = Object.fromEntries(new FormData(form));
    if (data.course_id) data.course_id = Number(data.course_id);
    if (data.year_level) data.year_level = Number(data.year_level);

    const saved = await studentsApi.updateMyProfile(data);
    state.user.student = { ...state.user.student, ...saved };     // keep the top bar and dashboard current
    showName();
    notify("Profile saved.");
    refresh();
});

// ------------------------------------------------------------ change request

function valueControl(fieldName) {
    if (fieldName === "course_id") return selectField("New course", "new_value", courseOptions(), student.course.id);
    if (fieldName === "year_level") return selectField("New year level", "new_value", yearOptions(), student.year_level);
    if (fieldName === "middle_name") {
        return field("New middle name (leave empty to remove it)", "new_value", student.middle_name ?? "", "text", { required: false });
    }
    return field("New " + NAME_LABELS[fieldName].toLowerCase(), "new_value", student[fieldName]);
}

onAction("change:open", () => openModal({
    title: "Request a change",
    submit: "Send Request",
    body: `
        <p>The administrator will review your request. Your details change only after it is approved.</p>
        ${selectField("What needs to change?", "field_name", [
            ["first_name", "First name"], ["middle_name", "Middle name"], ["last_name", "Last name"],
            ["course_id", "Course"], ["year_level", "Year level"],
        ], "first_name", { required: true, "data-change": "change:field" })}
        <div id="changeValueBox">${valueControl("first_name")}</div>
        ${textArea("Reason (required)", "reason")}
    `,
    onSubmit: async data => {
        await requestsApi.createChangeRequest({
            field_name: data.get("field_name"),
            new_value: data.get("new_value"),
            reason: data.get("reason"),
        });
        return { message: "Request sent to the administrator." };
    },
}));

onChange("change:field", select => {
    $("changeValueBox").innerHTML = valueControl(select.value);
});