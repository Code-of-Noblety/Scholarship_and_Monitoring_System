import { api } from "./client.js";

export const listRecords = () => api.get("/api/academic-records");
export const addRecord = data => api.post("/api/academic-records", data);
export const previewEligibility = gpa => api.get(`/api/academic-records/preview?gpa=${encodeURIComponent(gpa)}`);
