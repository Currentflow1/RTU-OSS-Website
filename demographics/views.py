from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render


from .models import DemographicReport


def _visible_reports(request):
    """Superusers can preview drafts; everyone else sees published only."""
    reports = DemographicReport.objects.all()
    if not request.user.is_superuser:
        reports = reports.filter(is_published=True)
    return reports


def report_list(request):
    reports = DemographicReport.objects.filter(is_published=True)
    page_obj = Paginator(reports, 9).get_page(request.GET.get("page"))

    return render(request, "demographics/report_list.html", {"page_obj": page_obj})


def report_detail(request, slug):
    report = get_object_or_404(
        _visible_reports(request).prefetch_related("charts", "figures"),
        slug=slug,
    )

    return render(request, "demographics/report_detail.html", {"report": report})

def report_file(request, slug):
    report = get_object_or_404(_visible_reports(request), slug=slug)

    if not report.document:
        raise Http404("This report has no PDF.")

    response = FileResponse(
        report.document.open("rb"),
        content_type="application/pdf",
    )
    response["Content-Disposition"] = "inline"

    return response