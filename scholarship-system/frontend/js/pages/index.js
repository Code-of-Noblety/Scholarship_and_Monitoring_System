// Page name (from config.js MENUS) -> function that returns its HTML.

import { renderDashboard } from "./dashboard.js";
import { renderProfile } from "./profile.js";
import { renderPrograms } from "./programs.js";
import { renderApplications } from "./applications.js";
import { renderDocuments } from "./documents.js";
import { renderAcademics } from "./academics.js";
import { renderPayments } from "./payments.js";
import { renderStudents } from "./students.js";
import { renderUsers } from "./users.js";
import { renderAudit } from "./audit.js";

export const PAGES = {
    dashboard: renderDashboard,
    profile: renderProfile,
    programs: renderPrograms,
    applications: renderApplications,
    documents: renderDocuments,
    academics: renderAcademics,
    billing: renderPayments,
    students: renderStudents,
    users: renderUsers,
    audit: renderAudit,
};
