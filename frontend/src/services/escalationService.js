import apiClient from "../api/client";

export const escalationService = {
  policies: (params) => apiClient.get("/escalation/policies/", { params }).then((r) => r.data),
  createPolicy: (data) => apiClient.post("/escalation/policies/", data).then((r) => r.data),
  rules: (params) => apiClient.get("/escalation/rules/", { params }).then((r) => r.data),
  createRule: (data) => apiClient.post("/escalation/rules/", data).then((r) => r.data),
  events: (params) => apiClient.get("/escalation/events/", { params }).then((r) => r.data),
  acknowledgeEvent: (id) =>
    apiClient.post(`/escalation/events/${id}/acknowledge/`).then((r) => r.data),
  runSlaCheck: () => apiClient.post("/escalation/run-sla-check/").then((r) => r.data),
};
