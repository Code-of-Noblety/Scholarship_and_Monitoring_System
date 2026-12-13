import { api } from "./client.js";

export const getLookups = () => api.get("/api/lookups");
