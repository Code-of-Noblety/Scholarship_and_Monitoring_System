// Fixed app settings: which menu each role sees.

export const MENUS = {
    Applicant: [
        ["dashboard", "▦", "Dashboard"],
        ["profile", "♙", "My Profile"],
        ["programs", "▣", "Scholarship Programs"],
        ["applications", "▤", "My Applications"],
        ["documents", "▧", "My Documents"],
        ["academics", "▥", "Academic Records"],
        ["billing", "₱", "Billing & Allowance"],
    ],
    Administrator: [
        ["dashboard", "▦", "Dashboard"],
        ["students", "♙", "Student Management"],
        ["programs", "▣", "Scholarship Programs"],
        ["applications", "▤", "Applications"],
        ["documents", "▧", "Document Verification"],
        ["academics", "▥", "Academic Monitoring"],
        ["billing", "₱", "Billing & Disbursements"],
        ["users", "⚙", "User Management"],
        ["audit", "☰", "Audit Log"],
    ],
};

export const APPLICATION_STATUSES = ["Submitted", "Under Review", "Approved", "Rejected"];
