from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from org.forms import AnnouncementForm
from org.models import Announcement
from org.services import generate_unique_slug  # or: from ..services import ...

from ..permissions import superuser_required


@superuser_required
def announcement_list(request):
    announcements = Announcement.objects.order_by("-published_at", "-created_at")

    return render(
        request,
        "dashboard/announcements/list.html",
        {"announcements": announcements},
    )


@superuser_required
def announcement_create(request):
    form = AnnouncementForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        announcement = form.save(commit=False)
        announcement.slug = generate_unique_slug(Announcement, announcement.title)
        announcement.save()
        return redirect("dashboard:announcement_list")

    return render(
        request,
        "dashboard/announcements/form.html",
        {"form": form, "page_title": "Create Announcement"},
    )


@superuser_required
def announcement_edit(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    form = AnnouncementForm(request.POST or None, instance=announcement)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("dashboard:announcement_list")

    return render(
        request,
        "dashboard/announcements/form.html",
        {
            "form": form,
            "page_title": "Edit Announcement",
            "announcement": announcement,
        },
    )


@superuser_required
@require_POST
def announcement_delete(request, pk):
    get_object_or_404(Announcement, pk=pk).delete()
    return redirect("dashboard:announcement_list")