from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render

from .models import DemographicCategory, DemographicReport

PUBLISHED_COUNT = Count("reports", filter=Q(reports__is_published=True))

NEWEST_FIRST = ("-published_at", "-created_at")


def _visible_reports(request):
    """Superusers can preview drafts; everyone else sees published only."""
    reports = DemographicReport.objects.all()
    if not request.user.is_superuser:
        reports = reports.filter(is_published=True)
    return reports


def report_list(request):
    categories = DemographicCategory.objects.annotate(
        report_count=PUBLISHED_COUNT
    ).order_by("name")  # alphabetical

    reports = (
        DemographicReport.objects.filter(is_published=True)
        .select_related("category")
        .order_by(*NEWEST_FIRST)
    )
    page_obj = Paginator(reports, 8).get_page(request.GET.get("page"))

    return render(
        request,
        "demographics/report_list.html",
        {"categories": categories, "page_obj": page_obj},
    )


def category_detail(request, slug):
    category = get_object_or_404(
        DemographicCategory.objects.annotate(report_count=PUBLISHED_COUNT),
        slug=slug,
    )

    reports = (
        DemographicReport.objects.filter(category=category, is_published=True)
        .select_related("category")
        .order_by(*NEWEST_FIRST)
    )
    page_obj = Paginator(reports, 8).get_page(request.GET.get("page"))

    return render(
        request,
        "demographics/category_detail.html",
        {"category": category, "page_obj": page_obj},
    )


def report_detail(request, slug):
    report = get_object_or_404(
        _visible_reports(request)
        .select_related("category")
        .prefetch_related("figures", "charts"),
        slug=slug,
    )

    return render(request, "demographics/report_detail.html", {"report": report})


def report_file(request, slug):
    report = get_object_or_404(_visible_reports(request), slug=slug)

    if not report.document:
        raise Http404

    response = FileResponse(
        report.document.open("rb"),
        content_type="application/pdf",
    )
    response["Content-Disposition"] = "inline"

    return response