import { api } from "./client.js";

export const listPayments = () => api.get("/api/disbursements");
export const createPayment = data => api.post("/api/disbursements", data);
export const updatePayment = (id, data) => api.put(`/api/disbursements/${id}`, data);
