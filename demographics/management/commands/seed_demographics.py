from django.core.management.base import BaseCommand
from django.db import transaction

from demographics.models import DemographicCategory, DemographicReport, ReportChart

OLD_TITLE = "RTU Enrollment and Gender Diversity, AY 2014–2024 (Sample Data)"

LABELS = [f"AY {year}" for year in range(2014, 2025)]

FEMALE = [15878, 15739, 15717, 15593, 15459, 15345, 14759, 14363, 14291, 14523, 14806]
MALE = [14775, 14471, 14163, 13827, 13491, 13125, 12421, 11847, 11599, 11597, 11634]

TOTAL = [f + m for f, m in zip(FEMALE, MALE)]
FEMALE_SHARE = [round(f / t * 100, 1) for f, t in zip(FEMALE, TOTAL)]
CHANGE = [b - a for a, b in zip(TOTAL, TOTAL[1:])]
CHANGE_LABELS = LABELS[1:]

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

# Guard against typos: the real anchor values and the college totals must match.
assert TOTAL[0] == 30653 and TOTAL[-1] == 26440
assert sum(COLLEGE_FEMALE) == FEMALE[-1] and sum(COLLEGE_MALE) == MALE[-1]

SOURCE = (
    "Sample data. Only the AY 2014 (30,653) and AY 2024 (26,440) totals come "
    "from public figures; everything else is invented."
)
NOTE = (
    "SAMPLE DATA for layout testing. Replace or delete this report before "
    "publishing real findings."
)

CATEGORIES = {
    "Enrollment & Population": "How many students RTU enrolls, and how that number changes over time.",
    "Gender Diversity": "The gender makeup of the student population, by year and by college.",
}


def pct_change(old, new):
    return round((new - old) / old * 100, 1)


male_lean = max(range(len(COLLEGES)), key=lambda i: COLLEGE_MALE[i] / COLLEGE_TOTAL[i])
male_lean_share = round(COLLEGE_MALE[male_lean] / COLLEGE_TOTAL[male_lean] * 100, 1)
steepest = CHANGE.index(min(CHANGE))
low = TOTAL.index(min(TOTAL))

REPORTS = [
    {
        "title": "RTU Enrollment Trends, AY 2014–2024 (Sample Data)",
        "category": "Enrollment & Population",
        "summary": (
            "How total enrollment moved across ten academic years, with a "
            "look at year-over-year change and the college breakdown. " + NOTE
        ),
        "period_covered": "AY 2014–2024",
        "year": 2024,
        "prepared_by": "Sample data",
        "data_source": SOURCE,
        "methodology": (
            "Figures are placeholders. A real report would describe the "
            "registrar records used, the cut-off date for each count, and "
            "which student types are included."
        ),
        "key_findings": "\n".join([
            f"Enrollment moved from {TOTAL[0]:,} (AY 2014) to {TOTAL[-1]:,} (AY 2024), "
            f"a change of {pct_change(TOTAL[0], TOTAL[-1])}%.",
            f"The steepest drop was {-min(CHANGE):,} students in {CHANGE_LABELS[steepest]}.",
            f"Enrollment is up {TOTAL[-1] - min(TOTAL):,} students from its low in {LABELS[low]}.",
        ]),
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
                "title": "Year-over-Year Change",
                "description": "Sample data. Students gained or lost compared with the previous year.",
                "chart_type": "bar",
                "labels": CHANGE_LABELS,
                "datasets": [{"label": "Change", "data": CHANGE}],
            },
            {
                "title": "Enrollment by College, AY 2024",
                "description": "Sample data. College names are placeholders.",
                "chart_type": "doughnut",
                "labels": COLLEGES,
                "datasets": [{"label": "AY 2024", "data": COLLEGE_TOTAL}],
            },
        ],
    },
    {
        "title": "Gender Diversity at RTU, AY 2014–2024 (Sample Data)",
        "category": "Gender Diversity",
        "summary": (
            "The gender split of the student population over ten academic "
            "years, and how it differs between colleges. " + NOTE
        ),
        "period_covered": "AY 2014–2024",
        "year": 2024,
        "prepared_by": "Sample data",
        "data_source": SOURCE,
        "methodology": (
            "Figures are placeholders. A real report would explain how gender "
            "is recorded, and how students with no recorded gender are handled."
        ),
        "key_findings": "\n".join([
            f"The female share grew from {FEMALE_SHARE[0]}% (AY 2014) to {FEMALE_SHARE[-1]}% (AY 2024).",
            f"Female students outnumbered male students by {FEMALE[-1] - MALE[-1]:,} in AY 2024.",
            f"{COLLEGES[male_lean]} has the highest male share of any college ({male_lean_share}%).",
        ]),
        "charts": [
            {
                "title": "Enrollment by Gender",
                "description": "Sample data.",
                "chart_type": "bar",
                "stacked": True,
                "full_width": True,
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
                "full_width": True,
                "labels": COLLEGES,
                "datasets": [
                    {"label": "Female", "data": COLLEGE_FEMALE},
                    {"label": "Male", "data": COLLEGE_MALE},
                ],
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Create (or refresh) sample demographics categories, reports and charts."

    @transaction.atomic
    def handle(self, *args, **options):
        DemographicReport.objects.filter(title=OLD_TITLE).delete()

        categories = {}
        for name, description in CATEGORIES.items():
            categories[name], _ = DemographicCategory.objects.get_or_create(
                name=name, defaults={"description": description}
            )

        for spec in REPORTS:
            fields = {
                key: value
                for key, value in spec.items()
                if key not in ("title", "category", "charts")
            }

            report, created = DemographicReport.objects.update_or_create(
                title=spec["title"],
                defaults={
                    **fields,
                    "category": categories[spec["category"]],
                    "is_published": True,
                },
            )

            report.charts.all().delete()
            for order, chart in enumerate(spec["charts"], start=1):
                ReportChart.objects.create(report=report, order=order, **chart)

            action = "Created" if created else "Refreshed"
            self.stdout.write(self.style.SUCCESS(f"{action}: {report.get_absolute_url()}"))