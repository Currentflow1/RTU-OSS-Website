from django.core.management.base import BaseCommand
from django.db import transaction

from demographics.models import DemographicReport, ReportChart

NOTE = (
    "SAMPLE DATA for layout testing. {anchor}"
    "Every other number is made up. "
    "Replace or delete this report before publishing real findings."
)

LABELS = [f"AY {year}" for year in range(2014, 2025)]

# ---------------------------------------------------------------- enrollment
FEMALE = [15878, 15739, 15717, 15593, 15459, 15345, 14759, 14363, 14291, 14523, 14806]
MALE = [14775, 14471, 14163, 13827, 13491, 13125, 12421, 11847, 11599, 11597, 11634]
TOTAL = [f + m for f, m in zip(FEMALE, MALE)]
FEMALE_SHARE = [round(f / t * 100, 1) for f, t in zip(FEMALE, TOTAL)]

COLLEGES = [
    "Arts & Sciences",
    "Business & Accountancy",
    "Education",
    "Engineering & Architecture",
    "Industrial & Info. Tech",
    "Graduate School",
]
COLLEGE_FEMALE = [3150, 3900, 3300, 1950, 1600, 906]
COLLEGE_MALE = [1650, 2100, 1200, 3300, 3050, 334]
COLLEGE_TOTAL = [f + m for f, m in zip(COLLEGE_FEMALE, COLLEGE_MALE)]
COLLEGE_TOTAL_2019 = [5100, 6700, 4600, 5400, 5100, 1570]

PROGRAMS = [
    "BS Information Technology",
    "BS Accountancy",
    "BS Business Administration",
    "BS Education (Secondary)",
    "BS Civil Engineering",
    "BS Computer Engineering",
    "BS Architecture",
    "BS Psychology",
]
PROGRAM_ENROLLMENT = [3400, 2900, 2700, 2500, 2300, 1900, 1500, 1300]

CAMPUSES = ["Main Campus", "Second Campus", "Extension Campuses"]
CAMPUS_ENROLLMENT = [17200, 7240, 2000]

YEAR_LEVELS = ["1st Year", "2nd Year", "3rd Year", "4th Year+"]
YEAR_LEVEL_ENROLLMENT = [7400, 6600, 6000, 5200]

# --------------------------------------------------------------- admissions
FRESHMEN = [7200, 7050, 6900, 6850, 6700, 6400, 5600, 5900, 6100, 6800, 7000]
GRADUATES = [4300, 4400, 4500, 4600, 4700, 4800, 4500, 4100, 4300, 4900, 5200]
APPLICANTS = [21000, 22500, 23800, 24500, 26000, 27200, 21500, 24000, 28500, 31000, 33500]
ADMITTED = [8000, 7800, 7600, 7500, 7300, 7000, 6000, 6300, 6500, 7100, 7400]
ACCEPTANCE_RATE = [round(a / p * 100, 1) for a, p in zip(ADMITTED, APPLICANTS)]
RETENTION = [88, 88, 89, 89, 90, 87, 84, 86, 88, 90, 91]

# ---------------------------------------------------------------- licensure
RTU_PASSING = [58, 60, 61, 63, 64, 62, 59, 66, 68, 70, 72]
NATIONAL_PASSING = [47, 48, 49, 50, 52, 50, 48, 53, 55, 56, 58]
EXAMINEES = [820, 850, 880, 910, 940, 960, 700, 780, 860, 930, 980]
PASSERS = [round(e * r / 100) for e, r in zip(EXAMINEES, RTU_PASSING)]
EXAMS = ["Civil Engineer", "Accountant (CPA)", "Teacher (LET)", "Architect", "Electronics Engineer"]
EXAM_RTU = [74, 52, 78, 61, 69]
EXAM_NATIONAL = [60, 45, 40, 47, 55]

# ------------------------------------------------------------ student profile
SCHOLARSHIP = ["Free tuition (state law)", "Academic scholars", "Other scholarships", "Non-scholars"]
SCHOLARSHIP_COUNT = [15800, 2100, 1540, 7000]

RESIDENCE = ["Mandaluyong", "Pasig", "Manila", "Quezon City", "Other Metro Manila", "Outside Metro Manila"]
RESIDENCE_COUNT = [6200, 4100, 3500, 3000, 4400, 5240]

AGE_GROUPS = ["17 and below", "18–19", "20–21", "22–24", "25 and above"]
AGE_COUNT = [1800, 9400, 9100, 3900, 2240]

# Guard against typos: anchors and breakdown totals must agree.
assert TOTAL[0] == 30653 and TOTAL[-1] == 26440
assert sum(COLLEGE_FEMALE) == FEMALE[-1] and sum(COLLEGE_MALE) == MALE[-1]
assert sum(COLLEGE_TOTAL_2019) == TOTAL[5]
assert sum(CAMPUS_ENROLLMENT) == TOTAL[-1]
assert sum(YEAR_LEVEL_ENROLLMENT) == TOTAL[-1] - COLLEGE_TOTAL[-1]  # undergrads only
assert sum(SCHOLARSHIP_COUNT) == TOTAL[-1]
assert sum(RESIDENCE_COUNT) == TOTAL[-1]
assert sum(AGE_COUNT) == TOTAL[-1]
for series in (
    FRESHMEN, GRADUATES, APPLICANTS, ADMITTED, RETENTION,
    RTU_PASSING, NATIONAL_PASSING, EXAMINEES, PASSERS,
):
    assert len(series) == len(LABELS)
assert len(PROGRAMS) == len(PROGRAM_ENROLLMENT)
assert len(EXAMS) == len(EXAM_RTU) == len(EXAM_NATIONAL)

REPORTS = [
    {
        "title": "RTU Enrollment and Gender Diversity, AY 2014–2024 (Sample Data)",
        "year": 2024,
        "summary": NOTE.format(
            anchor="Only the total enrollment for AY 2014 (30,653) and AY 2024 (26,440) "
            "comes from public figures. "
        ),
        "charts": [
            {
                "title": "Total Enrollment",
                "description": "AY 2014 and AY 2024 are public figures; the years in between are sample data.",
                "chart_type": "line",
                "full_width": True,
                "begin_at_zero": False,
                "labels": LABELS,
                "datasets": [{"label": "Total enrollment", "data": TOTAL}],
            },
            {
                "title": "Enrollment by Gender",
                "description": "Sample data.",
                "chart_type": "bar",
                "stacked": True,
                "labels": LABELS,
                "datasets": [
                    {"label": "Female", "data": FEMALE},
                    {"label": "Male", "data": MALE},
                ],
            },
            {
                "title": "Female Share of Enrollment",
                "description": "Sample data.",
                "chart_type": "line",
                "begin_at_zero": False,
                "unit": "%",
                "labels": LABELS,
                "datasets": [{"label": "Female share", "data": FEMALE_SHARE}],
            },
            {
                "title": "Gender Split, AY 2024",
                "description": "Sample data.",
                "chart_type": "doughnut",
                "labels": ["Female", "Male"],
                "datasets": [{"label": "AY 2024", "data": [FEMALE[-1], MALE[-1]]}],
            },
            {
                "title": "Gender by College, AY 2024",
                "description": "Sample data. College names are placeholders.",
                "chart_type": "hbar",
                "stacked": True,
                "labels": COLLEGES,
                "datasets": [
                    {"label": "Female", "data": COLLEGE_FEMALE},
                    {"label": "Male", "data": COLLEGE_MALE},
                ],
            },
        ],
    },
    {
        "title": "RTU Colleges, Programs and Campuses, AY 2024 (Sample Data)",
        "year": 2024,
        "summary": NOTE.format(
            anchor="Only the AY 2024 total enrollment (26,440) comes from public figures. "
            "College, program and campus names are placeholders. "
        ),
        "charts": [
            {
                "title": "Enrollment by College, AY 2024",
                "description": "Sample data. Female and male combined.",
                "chart_type": "doughnut",
                "labels": COLLEGES,
                "datasets": [{"label": "AY 2024", "data": COLLEGE_TOTAL}],
            },
            {
                "title": "Enrollment by Campus, AY 2024",
                "description": "Sample data.",
                "chart_type": "bar",
                "labels": CAMPUSES,
                "datasets": [{"label": "Students", "data": CAMPUS_ENROLLMENT}],
            },
            {
                "title": "Top Programs by Enrollment, AY 2024",
                "description": "Sample data. The list is not exhaustive.",
                "chart_type": "hbar",
                "full_width": True,
                "labels": PROGRAMS,
                "datasets": [{"label": "Students", "data": PROGRAM_ENROLLMENT}],
            },
            {
                "title": "Undergraduates by Year Level, AY 2024",
                "description": "Sample data. Excludes the Graduate School.",
                "chart_type": "bar",
                "labels": YEAR_LEVELS,
                "datasets": [{"label": "Students", "data": YEAR_LEVEL_ENROLLMENT}],
            },
            {
                "title": "Enrollment by College, AY 2019 vs. AY 2024",
                "description": "Sample data.",
                "chart_type": "bar",
                "full_width": True,
                "labels": COLLEGES,
                "datasets": [
                    {"label": "AY 2019", "data": COLLEGE_TOTAL_2019},
                    {"label": "AY 2024", "data": COLLEGE_TOTAL},
                ],
            },
        ],
    },
    {
        "title": "RTU Admissions and Graduation Trends, AY 2014–2024 (Sample Data)",
        "year": 2024,
        "summary": NOTE.format(anchor="No figure in this report comes from public data. "),
        "charts": [
            {
                "title": "Incoming Freshmen vs. Graduates",
                "description": "Sample data. Shows the dip and rebound around AY 2020–2021.",
                "chart_type": "line",
                "full_width": True,
                "begin_at_zero": False,
                "labels": LABELS,
                "datasets": [
                    {"label": "Incoming freshmen", "data": FRESHMEN},
                    {"label": "Graduates", "data": GRADUATES},
                ],
            },
            {
                "title": "Applicants vs. Admitted Students",
                "description": "Sample data.",
                "chart_type": "bar",
                "full_width": True,
                "labels": LABELS,
                "datasets": [
                    {"label": "Applicants", "data": APPLICANTS},
                    {"label": "Admitted", "data": ADMITTED},
                ],
            },
            {
                "title": "Acceptance Rate",
                "description": "Sample data. Admitted divided by applicants.",
                "chart_type": "line",
                "begin_at_zero": False,
                "unit": "%",
                "labels": LABELS,
                "datasets": [{"label": "Acceptance rate", "data": ACCEPTANCE_RATE}],
            },
            {
                "title": "First-to-Second Year Retention",
                "description": "Sample data.",
                "chart_type": "line",
                "begin_at_zero": False,
                "unit": "%",
                "labels": LABELS,
                "datasets": [{"label": "Retention", "data": RETENTION}],
            },
        ],
    },
    {
        "title": "RTU Licensure Examination Performance, AY 2014–2024 (Sample Data)",
        "year": 2024,
        "summary": NOTE.format(anchor="No figure in this report comes from public data. "),
        "charts": [
            {
                "title": "Licensure Exam Passing Rate",
                "description": "Sample data. RTU vs. a made-up national average.",
                "chart_type": "line",
                "full_width": True,
                "begin_at_zero": False,
                "unit": "%",
                "labels": LABELS,
                "datasets": [
                    {"label": "RTU", "data": RTU_PASSING},
                    {"label": "National average", "data": NATIONAL_PASSING},
                ],
            },
            {
                "title": "Examinees vs. Passers",
                "description": "Sample data.",
                "chart_type": "bar",
                "labels": LABELS,
                "datasets": [
                    {"label": "Examinees", "data": EXAMINEES},
                    {"label": "Passers", "data": PASSERS},
                ],
            },
            {
                "title": "Passing Rate by Exam, AY 2024",
                "description": "Sample data. Exam list is a placeholder.",
                "chart_type": "hbar",
                "unit": "%",
                "labels": EXAMS,
                "datasets": [
                    {"label": "RTU", "data": EXAM_RTU},
                    {"label": "National average", "data": EXAM_NATIONAL},
                ],
            },
        ],
    },
    {
        "title": "RTU Student Profile, AY 2024 (Sample Data)",
        "year": 2024,
        "summary": NOTE.format(
            anchor="Only the AY 2024 total enrollment (26,440) comes from public figures. "
        ),
        "charts": [
            {
                "title": "Scholarship Status, AY 2024",
                "description": "Sample data.",
                "chart_type": "doughnut",
                "labels": SCHOLARSHIP,
                "datasets": [{"label": "AY 2024", "data": SCHOLARSHIP_COUNT}],
            },
            {
                "title": "Students by Age Group, AY 2024",
                "description": "Sample data.",
                "chart_type": "bar",
                "labels": AGE_GROUPS,
                "datasets": [{"label": "Students", "data": AGE_COUNT}],
            },
            {
                "title": "Students by Place of Residence, AY 2024",
                "description": "Sample data.",
                "chart_type": "hbar",
                "full_width": True,
                "labels": RESIDENCE,
                "datasets": [{"label": "Students", "data": RESIDENCE_COUNT}],
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Create (or refresh) sample demographics reports with charts."

    @transaction.atomic
    def handle(self, *args, **options):
        for data in REPORTS:
            report, created = DemographicReport.objects.get_or_create(
                title=data["title"],
                defaults={
                    "summary": data["summary"],
                    "year": data["year"],
                    "is_published": True,
                },
            )

            if not created:
                report.summary = data["summary"]
                report.year = data["year"]
                report.save(update_fields=["summary", "year"])

            report.charts.all().delete()

            for order, chart in enumerate(data["charts"], start=1):
                obj = ReportChart(report=report, order=order, **chart)
                obj.full_clean()
                obj.save()

            action = "Created" if created else "Refreshed"
            self.stdout.write(
                self.style.SUCCESS(
                    f"{action} ({len(data['charts'])} charts): {report.get_absolute_url()}"
                )
            )