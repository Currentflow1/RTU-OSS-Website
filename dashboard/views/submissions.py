from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.db.models import Count, Q

from research.models import ResearchTitle

from ..permissions import superuser_required

Status = ResearchTitle.PublicationStatus


@superuser_required
def submission_list(request):
    counts = ResearchTitle.objects.aggregate(
        total=Count("id"),
        pending=Count("id", filter=Q(publication_status=Status.PENDING)),
        published=Count("id", filter=Q(publication_status=Status.PUBLISHED)),
        rejected=Count("id", filter=Q(publication_status=Status.REJECTED)),
    )

    submissions = (
        ResearchTitle.objects
        .filter(publication_status=Status.PENDING)
        .select_related("research_field", "submitted_by")
        .order_by("-created_at")
    )

    return render(
        request,
        "dashboard/submissions/list.html",
        {"submissions": submissions, "counts": counts},
    )


@superuser_required
def submission_detail(request, pk):
    submission = get_object_or_404(
        ResearchTitle.objects.select_related("research_field", "submitted_by"),
        pk=pk,
    )

    return render(
        request,
        "dashboard/submissions/detail.html",
        {
            "submission": submission,
            "paper": submission.papers.first(),
        },
    )


@superuser_required
@require_POST
def submission_approve(request, pk):
    submission = get_object_or_404(
        ResearchTitle, pk=pk, publication_status=Status.PENDING
    )

    submission.publication_status = Status.PUBLISHED
    submission.publication_date = timezone.now().date()
    submission.save(
        update_fields=["publication_status", "publication_date", "updated_at"]
    )

    return redirect("dashboard:submission_list")


@superuser_required
@require_POST
def submission_reject(request, pk):
    submission = get_object_or_404(
        ResearchTitle, pk=pk, publication_status=Status.PENDING
    )

    submission.publication_status = Status.REJECTED
    submission.save(update_fields=["publication_status", "updated_at"])

    return redirect("dashboard:submission_list")