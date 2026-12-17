"""CSV, Excel, and PDF report generators for CivicConnect."""

import csv
import io

from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

REPORT_HEADERS = [
    "Reference",
    "Title",
    "Category",
    "Department",
    "Ward",
    "Status",
    "Priority",
    "Overdue",
    "Created At",
]


def _serialize_rows(qs):
    rows = []
    for c in qs[:1000]:
        rows.append(
            [
                c.reference_number,
                c.title[:60],
                c.category.name if c.category else "",
                c.department.name if c.department else "",
                c.ward.name if c.ward else "",
                c.status,
                c.priority,
                "Yes" if c.is_overdue else "No",
                c.created_at.strftime("%Y-%m-%d %H:%M"),
            ]
        )
    return rows


def export_complaints_csv(qs):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="civicconnect_complaints_report.csv"'
    writer = csv.writer(response)
    writer.writerow(REPORT_HEADERS)
    for row in _serialize_rows(qs):
        writer.writerow(row)
    return response


def export_complaints_excel(qs):
    wb = Workbook()
    ws = wb.active
    ws.title = "Grievance Report"
    ws.append(REPORT_HEADERS)
    for row in _serialize_rows(qs):
        ws.append(row)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    response = HttpResponse(
        output.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = 'attachment; filename="civicconnect_complaints_report.xlsx"'
    return response


def export_complaints_pdf(qs, overview):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = [
        Paragraph("CivicConnect – Municipal Grievance Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(
            f"Total: {overview['total_complaints']} | Resolved: {overview['resolved_complaints']} | "
            f"Pending: {overview['pending_complaints']} | Overdue: {overview['overdue_complaints']} | "
            f"Resolution Rate: {overview['resolution_rate']}%",
            styles["Normal"],
        ),
        Spacer(1, 14),
    ]

    table_data = [REPORT_HEADERS[:7]] + [r[:7] for r in _serialize_rows(qs)[:100]]
    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)

    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="civicconnect_complaints_report.pdf"'
    return response
