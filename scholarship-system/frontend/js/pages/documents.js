import * as documentsApi from "../api/documents.js";
import { listApplications } from "../api/applications.js";
import { onAction } from "../core/actions.js";
import { isAdmin } from "../core/state.js";
import { badge } from "../components/badge.js";
import { readinessState } from "../components/checklist.js";
import { selectField, textArea } from "../components/form.js";
import { actionButton, heading, hint, panel, smallButton, toolbar } from "../components/layout.js";
import { openModal } from "../components/modal.js";
import { searchBox, statusFilter, table } from "../components/table.js";
import { chosenFiles, uploadRow } from "../components/uploadRows.js";
import { applicationCode, dateOnly } from "../utils/format.js";
import { esc } from "../utils/dom.js";

let rows = [];

const viewLink = id =>
    `<a class="small-btn" href="${documentsApi.documentFileUrl(id)}" target="_blank" rel="noopener">View</a>`;

const neededText = ids => ids.length ? ids.map(applicationCode).join(", ") : "No open application";

// ------------------------------------------------------------ student

async function studentPage() {
    const [mine, apps] = await Promise.all([documentsApi.myDocuments(), listApplications()]);
    rows = mine.items;

    const needsUpload = rows.some(r => r.needed_by.length &&
        (!r.document || r.document.verification_status === "Rejected"));

    const readiness = apps.items.map(a => {
        const [kind, icon, text] = readinessState(a);
        return `
            <li class="check-row ${kind}">
                <span>${icon}</span> ${applicationCode(a.id)} · ${esc(a.program.name)}
                <small>${esc(text)}</small>
            </li>`;
    }).join("");

    return `
        ${heading("My Documents", "Upload each document once. It is used for every application that needs it.")}

        ${apps.items.length
            ? panel(`<ul class="checklist">${readiness}</ul>`, "Your applications")
            : `<p class="fit neutral">You can upload your documents now and apply later. They will be reused when you apply.</p>`}

        <div class="panel">
            ${toolbar(`<h3 style="margin:0">Your documents</h3>`,
                actionButton(needsUpload ? "+ Upload missing documents" : "+ Upload documents", "document:upload"))}
            ${table(
                ["Document", "Status", "File", "Uploaded", "Used by", "Note", "Action"],
                rows.map(({ document: d, document_type: type, needed_by }) => [
                    `<strong>${esc(type.name)}</strong>`,
                    d ? badge(d.verification_status) : badge("Not uploaded"),
                    esc(d?.file_name ?? "—"),
                    esc(d ? dateOnly(d.uploaded_at) : "—"),
                    esc(neededText(needed_by)),
                    esc(d?.remarks || "—"),
                    (d ? viewLink(d.id) : "") +
                    smallButton(!d ? "Upload" : d.verification_status === "Rejected" ? "Re-upload" : "Replace",
                        "document:upload", { type: type.id }),
                ])
            )}
        </div>
    `;
}

onAction("document:upload", button => {
    const only = Number(button.dataset.type) || null;
    const chosen = only ? rows.filter(r => r.document_type.id === only) : rows;

    openModal({
        title: only ? "Upload " + chosen[0].document_type.name : "Upload documents",
        submit: "Upload",
        body: `
            <p>PDF, JPG or PNG, up to 2 MB each. Choose only the files you want to upload.</p>
            ${chosen.map(row => uploadRow(row, "upload")).join("")}
            ${hint("Uploaded documents are checked by the administrator before an application can be approved.")}
        `,
        onSubmit: async data => {
            const { uploaded } = await documentsApi.uploadDocuments(chosenFiles(data));
            return { message: `${uploaded} document${uploaded === 1 ? "" : "s"} uploaded.` };
        },
    });
});

// ------------------------------------------------------------ administrator

const ORDER = { Pending: 0, Rejected: 1, Verified: 2 };

async function adminPage() {
    rows = (await documentsApi.listAllDocuments()).items
        .sort((a, b) => ORDER[a.verification_status] - ORDER[b.verification_status] || b.id - a.id);

    return `
        ${heading("Document Verification", "Documents waiting for verification are listed first.")}
        ${panel(`
            ${toolbar(searchBox() + statusFilter(["Pending", "Verified", "Rejected"]))}
            ${table(
                ["Student", "Document", "File", "Needed by", "Uploaded", "Status", "Action"],
                rows.map(d => [
                    esc(d.student.full_name),
                    esc(d.document_type.name),
                    esc(d.file_name),
                    esc(neededText(d.needed_by)),
                    esc(dateOnly(d.uploaded_at)),
                    badge(d.verification_status),
                    viewLink(d.id) + smallButton("Verify", "document:verify", { id: d.id }),
                ])
            )}
        `)}
    `;
}

onAction("document:verify", button => {
    const d = rows.find(r => r.id === Number(button.dataset.id));

    openModal({
        title: "Verify Document",
        submit: "Save",
        body: `
            <p><strong>${esc(d.student.full_name)}</strong> · ${esc(d.document_type.name)}</p>
            <p>${esc(d.file_name)} ${viewLink(d.id)}</p>
            ${selectField("Verification status", "verification_status",
                ["Pending", "Verified", "Rejected"], d.verification_status)}
            ${textArea("Note to the student (required if rejected)", "remarks", d.remarks || "")}
        `,
        onSubmit: async data => {
            await documentsApi.verifyDocument(d.id, Object.fromEntries(data));
            return { message: "Document updated." };
        },
    });
});

export const renderDocuments = () => (isAdmin() ? adminPage() : studentPage());
