import apiClient from "../api/client";

export const locationService = {
  municipalities: (params) =>
    apiClient.get("/locations/municipalities/", { params }).then((r) => r.data),
  createMunicipality: (data) =>
    apiClient.post("/locations/municipalities/", data).then((r) => r.data),
  zones: (params) => apiClient.get("/locations/zones/", { params }).then((r) => r.data),
  createZone: (data) => apiClient.post("/locations/zones/", data).then((r) => r.data),
  wards: (params) => apiClient.get("/locations/wards/", { params }).then((r) => r.data),
  createWard: (data) => apiClient.post("/locations/wards/", data).then((r) => r.data),
};
