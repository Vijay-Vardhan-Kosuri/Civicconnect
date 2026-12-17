import apiClient from "../api/client";

export const auditService = {
  list: (params) => apiClient.get("/audit/", { params }).then((r) => r.data),
};
