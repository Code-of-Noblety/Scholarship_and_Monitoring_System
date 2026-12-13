import { api } from "./client.js";

export const listAudit = () => api.get("/api/audit");
