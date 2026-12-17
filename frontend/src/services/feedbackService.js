import apiClient from "../api/client";

export const feedbackService = {
  list: (params) => apiClient.get("/feedback/", { params }).then((r) => r.data),
  submit: (data) => apiClient.post("/feedback/", data).then((r) => r.data),
  reviews: (params) => apiClient.get("/feedback/reviews/", { params }).then((r) => r.data),
  submitReview: (data) => apiClient.post("/feedback/reviews/", data).then((r) => r.data),
};
