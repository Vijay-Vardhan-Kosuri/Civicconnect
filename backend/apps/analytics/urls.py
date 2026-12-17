from django.urls import path

from .views import (
    AnalyticsOverviewView,
    CategoryAnalyticsView,
    DepartmentAnalyticsView,
    ExportReportView,
    MonthlyTrendsView,
    WardAnalyticsView,
)

urlpatterns = [
    path("overview/", AnalyticsOverviewView.as_view(), name="analytics-overview"),
    path("departments/", DepartmentAnalyticsView.as_view(), name="analytics-departments"),
    path("categories/", CategoryAnalyticsView.as_view(), name="analytics-categories"),
    path("wards/", WardAnalyticsView.as_view(), name="analytics-wards"),
    path("trends/", MonthlyTrendsView.as_view(), name="analytics-trends"),
    path("export/", ExportReportView.as_view(), name="analytics-export"),
]
