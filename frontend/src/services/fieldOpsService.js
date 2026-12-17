import apiClient from "../api/client";

export const fieldOpsService = {
  tasks: (params) => apiClient.get("/field-operations/tasks/", { params }).then((r) => r.data),
  activities: (complaintId) =>
    apiClient.get(`/field-operations/${complaintId}/progress/`).then((r) => r.data),
  addProgress: (complaintId, data) =>
    apiClient.post(`/field-operations/${complaintId}/progress/`, data).then((r) => r.data),
  submitResolution: (complaintId, data) =>
    apiClient.post(`/field-operations/${complaintId}/resolution/`, data).then((r) => r.data),
  resolutions: (params) =>
    apiClient.get("/field-operations/resolutions/", { params }).then((r) => r.data),
  approveResolution: (id, comments) =>
    apiClient.post(`/field-operations/resolutions/${id}/approve/`, { comments }).then((r) => r.data),
  rejectResolution: (id, comments) =>
    apiClient.post(`/field-operations/resolutions/${id}/reject/`, { comments }).then((r) => r.data),
};
