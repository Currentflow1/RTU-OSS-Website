from django.db.models import Count, Q
from django.shortcuts import render

from org.models import Announcement
from research.models import ResearchTitle

from ..permissions import superuser_required

Status = ResearchTitle.PublicationStatus


@superuser_required
def index(request):
    research_counts = ResearchTitle.objects.aggregate(
        pending=Count("id", filter=Q(publication_status=Status.PENDING)),
        published=Count("id", filter=Q(publication_status=Status.PUBLISHED)),
    )

    announcement_counts = Announcement.objects.aggregate(
        published=Count("id", filter=Q(is_published=True)),
        drafts=Count("id", filter=Q(is_published=False)),
    )

    return render(
        request,
        "dashboard/index.html",
        {
            "research_counts": research_counts,
            "announcement_counts": announcement_counts,
        },
    )