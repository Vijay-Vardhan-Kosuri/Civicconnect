from django.urls import path

from .views import CitizenDashboardView, CitizenProfileView

urlpatterns = [
    path("profile/", CitizenProfileView.as_view(), name="citizen-profile"),
    path("dashboard/", CitizenDashboardView.as_view(), name="citizen-dashboard"),
]
