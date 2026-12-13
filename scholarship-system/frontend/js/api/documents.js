import { api } from "./client.js";

export const listAllDocuments = () => api.get("/api/documents");        // administrator
export const myDocuments = () => api.get("/api/documents/mine");        // applicant
export const uploadDocuments = formData => api.upload("/api/documents", formData);
export const verifyDocument = (id, data) => api.patch(`/api/documents/${id}/verify`, data);
export const documentFileUrl = id => `/api/documents/${id}/file`;
