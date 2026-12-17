"""Management command to populate realistic demonstration data for CivicConnect."""

import os
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Permission, Role, RoleCode, User
from apps.assignments.models import ComplaintAssignment
from apps.citizens.models import CitizenProfile
from apps.complaints.models import (
    Complaint,
    ComplaintCategory,
    ComplaintPriority,
    ComplaintStatus,
    ComplaintStatusHistory,
    ComplaintSubcategory,
)
from apps.departments.models import Department
from apps.escalation.models import EscalationEvent, EscalationRule, SLAPolicy
from apps.feedback.models import ComplaintReview, Feedback
from apps.field_operations.models import FieldOfficerActivity, ResolutionSubmission
from apps.locations.models import Municipality, Ward, Zone
from apps.notifications.models import Notification, NotificationEventType, NotificationPreference


class Command(BaseCommand):
    help = "Populate CivicConnect with realistic municipal demonstration data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--demo-password",
            default=os.environ.get("CIVICCONNECT_DEMO_PASSWORD", "CivicDemo@2026!"),
            help="Password for local demo accounts (override via --demo-password or env).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        demo_password = options["demo_password"]
        self.stdout.write("Seeding CivicConnect roles and permissions...")

        role_defs = [
            (
                RoleCode.SUPER_ADMIN,
                "Super Admin",
                "Highest system authority across all municipalities.",
            ),
            (
                RoleCode.MUNICIPAL_ADMIN,
                "Municipal Admin",
                "Oversees operations within a municipality.",
            ),
            (
                RoleCode.DEPARTMENT_ADMIN,
                "Department Admin",
                "Manages a municipal service department.",
            ),
            (
                RoleCode.FIELD_OFFICER,
                "Field Officer",
                "Executes field inspections and resolves complaints.",
            ),
            (RoleCode.CITIZEN, "Citizen", "Submits grievances and tracks resolution."),
            (
                RoleCode.GRIEVANCE_REVIEWER,
                "Grievance Reviewer",
                "Conducts independent reviews of disputed/rejected cases.",
            ),
        ]
        roles = {}
        for code, name, desc in role_defs:
            role, _ = Role.objects.get_or_create(
                code=code, defaults={"name": name, "description": desc}
            )
            roles[code] = role

        perm_defs = [
            ("complaints.view_all", "View All Complaints", "complaints"),
            ("complaints.verify", "Verify Complaints", "complaints"),
            ("complaints.assign", "Assign Complaints", "assignments"),
            ("complaints.resolve", "Submit Resolution", "field_operations"),
            ("complaints.approve_resolution", "Approve Resolution", "field_operations"),
            ("departments.manage", "Manage Departments", "departments"),
            ("sla.manage", "Manage SLA Policies", "escalation"),
            ("audit.view", "View Audit Logs", "audit"),
            ("reviews.conduct", "Conduct Grievance Reviews", "feedback"),
        ]
        for pcode, pname, pmod in perm_defs:
            Permission.objects.get_or_create(code=pcode, defaults={"name": pname, "module": pmod})

        self.stdout.write("Seeding municipalities, zones, and wards...")
        metro, _ = Municipality.objects.get_or_create(
            code="METRO-NORTH",
            defaults={
                "name": "North Metro Municipal Corporation",
                "state": "Maharashtra",
                "contact_email": "support@northmetro.gov.example",
                "contact_phone": "+91-22-4000-1000",
                "address": "Civic Center Plaza, Sector 1",
                "latitude": 19.076000,
                "longitude": 72.877700,
            },
        )
        south_city, _ = Municipality.objects.get_or_create(
            code="SOUTH-CIVIC",
            defaults={
                "name": "South Valley Municipal Council",
                "state": "Karnataka",
                "contact_email": "helpdesk@southvalley.gov.example",
                "contact_phone": "+91-80-4000-2000",
                "address": "Municipal Bhavan, MG Road",
                "latitude": 12.971600,
                "longitude": 77.594600,
            },
        )

        zone_a, _ = Zone.objects.get_or_create(
            municipality=metro, code="ZN-CENTRAL", defaults={"name": "Central Zone"}
        )
        zone_b, _ = Zone.objects.get_or_create(
            municipality=metro, code="ZN-EAST", defaults={"name": "East Zone"}
        )
        zone_s, _ = Zone.objects.get_or_create(
            municipality=south_city, code="ZN-SOUTH", defaults={"name": "South Core Zone"}
        )

        wards_data = [
            (metro, zone_a, "W-01", "Gandhi Nagar", "400001", 19.0820, 72.8810),
            (metro, zone_a, "W-02", "Shivaji Park", "400002", 19.0710, 72.8680),
            (metro, zone_b, "W-03", "Lakeview Colony", "400003", 19.0900, 72.8950),
            (metro, zone_b, "W-04", "Industrial Estate", "400004", 19.0650, 72.9010),
            (south_city, zone_s, "W-101", "Indiranagar", "560038", 12.9784, 77.6408),
            (south_city, zone_s, "W-102", "Jayanagar", "560041", 12.9308, 77.5838),
        ]
        wards = {}
        for muni, zn, wnum, wname, postal, lat, lng in wards_data:
            w, _ = Ward.objects.get_or_create(
                municipality=muni,
                ward_number=wnum,
                defaults={
                    "zone": zn,
                    "name": wname,
                    "postal_code": postal,
                    "center_latitude": lat,
                    "center_longitude": lng,
                    "population_estimate": 45000,
                },
            )
            wards[wnum] = w

        self.stdout.write("Seeding departments...")
        dept_defs = [
            (
                metro,
                "ROADS",
                "Roads & Infrastructure",
                "Potholes, footpaths, bridges, and road markings.",
            ),
            (metro, "WATER", "Water Supply", "Pipeline leaks, contamination, and water pressure."),
            (
                metro,
                "SANITATION",
                "Sanitation & Waste Management",
                "Garbage collection, public toilets, and illegal dumping.",
            ),
            (metro, "LIGHTS", "Streetlight Maintenance", "Faulty streetlights and dark zones."),
            (metro, "DRAINAGE", "Drainage & Sewerage", "Blocked storm drains and sewer overflows."),
            (
                metro,
                "HEALTH",
                "Public Health",
                "Vector control, sanitation hazards, and public hygiene.",
            ),
            (south_city, "ROADS-S", "South Roads & Works", "Road maintenance in South Valley."),
            (south_city, "WATER-S", "South Water Board", "Water distribution in South Valley."),
        ]
        depts = {}
        for muni, dcode, dname, ddesc in dept_defs:
            d, _ = Department.objects.get_or_create(
                municipality=muni,
                code=dcode,
                defaults={
                    "name": dname,
                    "description": ddesc,
                    "contact_email": f"{dcode.lower()}@civicconnect.gov.example",
                },
            )
            depts[dcode] = d

        self.stdout.write("Seeding users across all 6 RBAC roles...")

        def ensure_user(
            email,
            full_name,
            role_code,
            municipality=None,
            department=None,
            ward=None,
            emp_id="",
            designation="",
        ):
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "full_name": full_name,
                    "role": roles[role_code],
                    "municipality": municipality,
                    "department": department,
                    "ward": ward,
                    "employee_id": emp_id,
                    "designation": designation,
                    "is_staff": role_code == RoleCode.SUPER_ADMIN,
                    "is_superuser": role_code == RoleCode.SUPER_ADMIN,
                    "phone_number": "+91-9876500000",
                    "address": "Municipal Quarters, Sector 2",
                },
            )
            if created:
                user.set_password(demo_password)
                user.save()
                NotificationPreference.objects.get_or_create(user=user)
                if role_code == RoleCode.CITIZEN:
                    CitizenProfile.objects.get_or_create(user=user)
            return user

        ensure_user(
            "superadmin@civicconnect.gov.example",
            "Dr. Rajesh Kulkarni",
            RoleCode.SUPER_ADMIN,
            emp_id="SA-001",
            designation="Chief Civic Commissioner",
        )
        muni_admin_1 = ensure_user(
            "municipal.north@civicconnect.gov.example",
            "Anita Deshmukh",
            RoleCode.MUNICIPAL_ADMIN,
            municipality=metro,
            emp_id="MA-101",
            designation="Municipal Commissioner (North)",
        )
        ensure_user(
            "municipal.south@civicconnect.gov.example",
            "Vikram Rao",
            RoleCode.MUNICIPAL_ADMIN,
            municipality=south_city,
            emp_id="MA-102",
            designation="Municipal Commissioner (South)",
        )

        dept_admin_roads = ensure_user(
            "roads.admin@civicconnect.gov.example",
            "Suresh Patil",
            RoleCode.DEPARTMENT_ADMIN,
            municipality=metro,
            department=depts["ROADS"],
            emp_id="DA-201",
            designation="Chief Roads Engineer",
        )
        dept_admin_water = ensure_user(
            "water.admin@civicconnect.gov.example",
            "Meera Iyer",
            RoleCode.DEPARTMENT_ADMIN,
            municipality=metro,
            department=depts["WATER"],
            emp_id="DA-202",
            designation="Water Supply Superintendent",
        )
        dept_admin_san = ensure_user(
            "sanitation.admin@civicconnect.gov.example",
            "Karan Malhotra",
            RoleCode.DEPARTMENT_ADMIN,
            municipality=metro,
            department=depts["SANITATION"],
            emp_id="DA-203",
            designation="Sanitation Director",
        )

        depts["ROADS"].head_admin = dept_admin_roads
        depts["ROADS"].save(update_fields=["head_admin"])
        depts["WATER"].head_admin = dept_admin_water
        depts["WATER"].save(update_fields=["head_admin"])
        depts["SANITATION"].head_admin = dept_admin_san
        depts["SANITATION"].save(update_fields=["head_admin"])

        officer_roads = ensure_user(
            "officer.roads@civicconnect.gov.example",
            "Ramesh Nair",
            RoleCode.FIELD_OFFICER,
            municipality=metro,
            department=depts["ROADS"],
            emp_id="FO-301",
            designation="Senior Field Inspector",
        )
        officer_water = ensure_user(
            "officer.water@civicconnect.gov.example",
            "Priya Sharma",
            RoleCode.FIELD_OFFICER,
            municipality=metro,
            department=depts["WATER"],
            emp_id="FO-302",
            designation="Pipeline Field Engineer",
        )
        officer_san = ensure_user(
            "officer.sanitation@civicconnect.gov.example",
            "Deepak Verma",
            RoleCode.FIELD_OFFICER,
            municipality=metro,
            department=depts["SANITATION"],
            emp_id="FO-303",
            designation="Sanitation Field Supervisor",
        )

        reviewer = ensure_user(
            "reviewer@civicconnect.gov.example",
            "Justice (Retd.) Kavita Menon",
            RoleCode.GRIEVANCE_REVIEWER,
            municipality=metro,
            emp_id="GR-401",
            designation="Independent Grievance Ombudsman",
        )

        citizen_1 = ensure_user(
            "citizen1@example.com",
            "Aarav Mehta",
            RoleCode.CITIZEN,
            municipality=metro,
            ward=wards["W-01"],
        )
        citizen_2 = ensure_user(
            "citizen2@example.com",
            "Neha Kapoor",
            RoleCode.CITIZEN,
            municipality=metro,
            ward=wards["W-02"],
        )
        citizen_3 = ensure_user(
            "citizen3@example.com",
            "Siddharth Joshi",
            RoleCode.CITIZEN,
            municipality=south_city,
            ward=wards["W-101"],
        )

        self.stdout.write("Seeding 11 complaint categories & SLA policies...")
        cat_defs = [
            ("ROAD_DAMAGE", "Road Damage", "ROADS", "Construction"),
            ("WATER_SUPPLY", "Water Supply", "WATER", "Droplets"),
            ("STREETLIGHT_FAILURE", "Streetlight Failure", "LIGHTS", "Lightbulb"),
            ("GARBAGE_COLLECTION", "Garbage Collection", "SANITATION", "Trash2"),
            ("DRAINAGE_PROBLEMS", "Drainage Problems", "DRAINAGE", "Waves"),
            ("SEWERAGE_ISSUES", "Sewerage Issues", "DRAINAGE", "AlertTriangle"),
            ("PUBLIC_SANITATION", "Public Sanitation", "SANITATION", "ShieldAlert"),
            ("PUBLIC_INFRASTRUCTURE", "Public Infrastructure", "ROADS", "Building2"),
            ("ILLEGAL_DUMPING", "Illegal Dumping", "SANITATION", "Ban"),
            ("PUBLIC_HEALTH", "Public Health", "HEALTH", "HeartPulse"),
            ("OTHER_MUNICIPAL", "Other Municipal Issues", "ROADS", "HelpCircle"),
        ]
        cats = {}
        for ccode, cname, dkey, icon in cat_defs:
            cat, _ = ComplaintCategory.objects.get_or_create(
                code=ccode,
                defaults={
                    "name": cname,
                    "default_department": depts.get(dkey),
                    "icon_name": icon,
                },
            )
            cats[ccode] = cat
            ComplaintSubcategory.objects.get_or_create(
                category=cat, code=f"{ccode}_GEN", defaults={"name": f"General {cname}"}
            )

        for prio, hrs in [
            (ComplaintPriority.CRITICAL, 24),
            (ComplaintPriority.HIGH, 48),
            (ComplaintPriority.MEDIUM, 120),
            (ComplaintPriority.LOW, 168),
        ]:
            SLAPolicy.objects.get_or_create(
                category=None,
                priority=prio,
                defaults={"name": f"Default {prio} SLA", "target_hours": hrs},
            )

        EscalationRule.objects.get_or_create(
            level=1,
            defaults={
                "name": "Tier 1 Overdue Escalation",
                "overdue_hours_threshold": 0,
                "escalate_to_role": RoleCode.MUNICIPAL_ADMIN,
            },
        )
        EscalationRule.objects.get_or_create(
            level=2,
            defaults={
                "name": "Tier 2 Critical Escalation",
                "overdue_hours_threshold": 24,
                "escalate_to_role": RoleCode.SUPER_ADMIN,
                "notify_super_admin": True,
            },
        )

        if Complaint.objects.count() == 0:
            self.stdout.write("Seeding sample complaints across lifecycle statuses...")
            now = timezone.now()

            c1 = Complaint.objects.create(
                citizen=citizen_1,
                title="Deep pothole near Gandhi Nagar Main Junction",
                description="A 3-foot wide pothole has formed near the bus stop causing traffic congestion and two-wheeler accidents.",
                category=cats["ROAD_DAMAGE"],
                department=depts["ROADS"],
                municipality=metro,
                ward=wards["W-01"],
                exact_location="Gandhi Nagar Main Road, Opp. Central Bank",
                address="Plot 14, Gandhi Nagar, Ward W-01",
                latitude=19.082400,
                longitude=72.881500,
                status=ComplaintStatus.RESOLVED,
                priority=ComplaintPriority.HIGH,
                assigned_officer=officer_roads,
                verified_by=dept_admin_roads,
                verified_at=now - timedelta(days=3),
                expected_resolution_at=now - timedelta(days=1),
                resolved_at=now - timedelta(days=1, hours=4),
            )
            ComplaintStatusHistory.objects.create(
                complaint=c1,
                to_status=ComplaintStatus.SUBMITTED,
                changed_by=citizen_1,
                notes="Submitted",
            )
            ComplaintStatusHistory.objects.create(
                complaint=c1,
                from_status=ComplaintStatus.SUBMITTED,
                to_status=ComplaintStatus.VERIFIED,
                changed_by=dept_admin_roads,
                notes="Verified by Roads Dept",
            )
            ComplaintStatusHistory.objects.create(
                complaint=c1,
                from_status=ComplaintStatus.VERIFIED,
                to_status=ComplaintStatus.ASSIGNED,
                changed_by=dept_admin_roads,
                notes="Assigned to Ramesh Nair",
            )
            ComplaintStatusHistory.objects.create(
                complaint=c1,
                from_status=ComplaintStatus.ASSIGNED,
                to_status=ComplaintStatus.RESOLVED,
                changed_by=dept_admin_roads,
                notes="Asphalt patching completed and approved.",
            )

            ComplaintAssignment.objects.create(
                complaint=c1,
                department=depts["ROADS"],
                field_officer=officer_roads,
                assigned_by=dept_admin_roads,
                status="COMPLETED",
                completed_at=now - timedelta(days=1, hours=4),
            )
            FieldOfficerActivity.objects.create(
                complaint=c1,
                officer=officer_roads,
                activity_type="SITE_VISIT",
                notes="Inspected pothole dimensions; scheduled hot-mix asphalt crew.",
            )
            ResolutionSubmission.objects.create(
                complaint=c1,
                submitted_by=officer_roads,
                resolution_description="Completed hot-mix asphalt resurfacing and compacted road surface.",
                work_completed_at=now - timedelta(days=1, hours=6),
                approval_status="APPROVED",
                reviewed_by=dept_admin_roads,
                reviewed_at=now - timedelta(days=1, hours=4),
                review_comments="Verified photo evidence. Good work.",
            )
            Feedback.objects.create(
                complaint=c1,
                citizen=citizen_1,
                resolution_rating=5,
                satisfaction_rating=5,
                officer_professionalism_rating=5,
                resolution_quality="EXCELLENT",
                comments="Fixed quickly within 48 hours. Thank you!",
            )

            c2 = Complaint.objects.create(
                citizen=citizen_1,
                title="Burst water main leaking on 4th Cross Street",
                description="Continuous clean water leakage since early morning flooding the lane.",
                category=cats["WATER_SUPPLY"],
                department=depts["WATER"],
                municipality=metro,
                ward=wards["W-01"],
                exact_location="4th Cross Street, Gandhi Nagar",
                address="House 22, 4th Cross Street",
                latitude=19.083100,
                longitude=72.879800,
                status=ComplaintStatus.IN_PROGRESS,
                priority=ComplaintPriority.CRITICAL,
                assigned_officer=officer_water,
                verified_by=dept_admin_water,
                verified_at=now - timedelta(hours=8),
                expected_resolution_at=now + timedelta(hours=16),
            )
            ComplaintAssignment.objects.create(
                complaint=c2,
                department=depts["WATER"],
                field_officer=officer_water,
                assigned_by=dept_admin_water,
                status="ACTIVE",
            )
            FieldOfficerActivity.objects.create(
                complaint=c2,
                officer=officer_water,
                activity_type="PROGRESS_UPDATE",
                notes="Valve isolated; replacement gasket crew on site.",
            )

            c3 = Complaint.objects.create(
                citizen=citizen_2,
                title="Uncollected garbage pile near Shivaji Park Market",
                description="Waste bins have not been cleared for 4 days, creating foul odor.",
                category=cats["GARBAGE_COLLECTION"],
                department=depts["SANITATION"],
                municipality=metro,
                ward=wards["W-02"],
                exact_location="Shivaji Park Market Gate 2",
                address="Near Market Gate 2, Shivaji Park",
                latitude=19.071500,
                longitude=72.868900,
                status=ComplaintStatus.ESCALATED,
                priority=ComplaintPriority.HIGH,
                assigned_officer=officer_san,
                is_overdue=True,
                escalation_level=1,
                expected_resolution_at=now - timedelta(hours=12),
            )
            EscalationEvent.objects.create(
                complaint=c3,
                escalation_level=1,
                is_automatic=True,
                reason="Overdue by 12.0 hours past SLA deadline.",
            )

            Complaint.objects.create(
                citizen=citizen_2,
                title="Streetlights out on Lakeview Colony Avenue",
                description="Six consecutive LED poles are non-functional creating safety concerns at night.",
                category=cats["STREETLIGHT_FAILURE"],
                department=depts["LIGHTS"],
                municipality=metro,
                ward=wards["W-03"],
                exact_location="Lakeview Colony Avenue, Poles 12-17",
                address="Lakeview Colony, Ward W-03",
                latitude=19.090500,
                longitude=72.894200,
                status=ComplaintStatus.SUBMITTED,
                priority=ComplaintPriority.MEDIUM,
                expected_resolution_at=now + timedelta(days=5),
            )

            c5 = Complaint.objects.create(
                citizen=citizen_3,
                title="Blocked stormwater drain near Indiranagar 100ft Road",
                description="Drainage grate clogged with construction debris.",
                category=cats["DRAINAGE_PROBLEMS"],
                department=depts["ROADS-S"],
                municipality=south_city,
                ward=wards["W-101"],
                exact_location="100ft Road, Indiranagar",
                address="100ft Road, Indiranagar",
                latitude=12.978800,
                longitude=77.641200,
                status=ComplaintStatus.REJECTED,
                priority=ComplaintPriority.LOW,
                rejection_reason="Duplicate report of an already scheduled desilting drive.",
                expected_resolution_at=now + timedelta(days=7),
            )
            ComplaintReview.objects.create(
                complaint=c5,
                reviewer=reviewer,
                decision="UPHELD",
                findings="Verified scheduled municipal desilting work order covers this exact location.",
                recommended_action="Share work order schedule with citizen.",
                reviewed_at=now - timedelta(hours=2),
            )

            Notification.objects.create(
                recipient=citizen_1,
                complaint=c2,
                event_type=NotificationEventType.STATUS_UPDATED,
                title=f"Field Update: {c2.reference_number}",
                message="Pipeline engineer Priya Sharma is on site isolating the main valve.",
            )
            Notification.objects.create(
                recipient=muni_admin_1,
                complaint=c3,
                event_type=NotificationEventType.COMPLAINT_ESCALATED,
                title=f"SLA Escalation L1: {c3.reference_number}",
                message="Garbage collection complaint in Shivaji Park has breached SLA.",
            )

        self.stdout.write(
            self.style.SUCCESS("CivicConnect demonstration data seeded successfully.")
        )
