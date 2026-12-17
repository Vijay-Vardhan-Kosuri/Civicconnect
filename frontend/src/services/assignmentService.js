import apiClient from "../api/client";

export const assignmentService = {
  list: (params) => apiClient.get("/assignments/", { params }).then((r) => r.data),
  assign: (data) => apiClient.post("/assignments/", data).then((r) => r.data),
  history: (complaintId) =>
    apiClient.get("/assignments/history/", { params: { complaint: complaintId } }).then((r) => r.data),
};
