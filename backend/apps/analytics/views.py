from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsDepartmentAdminOrAbove

from .exports import (
    export_complaints_csv,
    export_complaints_excel,
    export_complaints_pdf,
)
from .services import (
    compute_category_breakdown,
    compute_department_breakdown,
    compute_monthly_trends,
    compute_overview_metrics,
    compute_ward_breakdown,
    get_scoped_complaints,
)


class AnalyticsOverviewView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = get_scoped_complaints(request.user, request.query_params)
        return Response(compute_overview_metrics(qs))


class DepartmentAnalyticsView(APIView):
    permission_classes = [IsDepartmentAdminOrAbove]

    def get(self, request):
        qs = get_scoped_complaints(request.user, request.query_params)
        return Response(compute_department_breakdown(qs))


class CategoryAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = get_scoped_complaints(request.user, request.query_params)
        return Response(compute_category_breakdown(qs))


class WardAnalyticsView(APIView):
    permission_classes = [IsDepartmentAdminOrAbove]

    def get(self, request):
        qs = get_scoped_complaints(request.user, request.query_params)
        return Response(compute_ward_breakdown(qs))


class MonthlyTrendsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = get_scoped_complaints(request.user, request.query_params)
        return Response(compute_monthly_trends(qs))


class ExportReportView(APIView):
    permission_classes = [IsDepartmentAdminOrAbove]

    def get(self, request):
        fmt = request.query_params.get("format", "csv").lower()
        qs = get_scoped_complaints(request.user, request.query_params)
        if fmt == "excel" or fmt == "xlsx":
            return export_complaints_excel(qs)
        if fmt == "pdf":
            overview = compute_overview_metrics(qs)
            return export_complaints_pdf(qs, overview)
        return export_complaints_csv(qs)
