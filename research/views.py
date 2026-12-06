from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ResearchSubmissionForm
from .models import ResearchField, ResearchPaper, ResearchTitle
from .services import (
    generate_unique_research_slug,
    search_research,
)

Status = ResearchTitle.PublicationStatus

PUBLISHED_COUNT = Count(
    "research_titles",
    filter=Q(research_titles__publication_status=Status.PUBLISHED),
)


def home(request):
    fields = (
        ResearchField.objects
        .annotate(research_count=PUBLISHED_COUNT)
        .only("id", "name", "slug")
        .order_by("name")[:6]
    )

    recent_research = (
        ResearchTitle.objects
        .filter(publication_status=Status.PUBLISHED)
        .select_related("research_field")
        .only(
            "id",
            "title",
            "slug",
            "publication_date",
            "research_field__id",
            "research_field__name",
            "research_field__slug",
        )
        .order_by("-created_at")[:5]
    )

    return render(
        request,
        "research/home.html",
        {
            "fields": fields,
            "recent_research": recent_research,
        },
    )


def search(request):
    query = request.GET.get("q", "").strip()
    field = request.GET.get("field", "").strip()

    results = (
        search_research(query=query, field=field)
        .select_related("research_field")
        .only(
            "id",
            "title",
            "slug",
            "description",
            "authors",
            "publication_date",
            "created_at",
            "research_field__id",
            "research_field__name",
            "research_field__slug",
        )
        .prefetch_related(
            Prefetch(
                "papers",
                queryset=ResearchPaper.objects.only(
                    "id",
                    "research_title_id",
                    "abstract",
                ),
            )
        )
    )

    paginator = Paginator(results, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    fields = ResearchField.objects.only("id", "name", "slug").order_by("name")

    return render(
        request,
        "research/search.html",
        {
            "query": query,
            "field": field,
            "page_obj": page_obj,
            "fields": fields,
        },
    )


def field_list(request):
    fields = (
        ResearchField.objects
        .annotate(research_count=PUBLISHED_COUNT)
        .order_by("name")
    )

    return render(request, "research/field_list.html", {"fields": fields})


def field_detail(request, slug):
    published = Q(research_titles__publication_status=Status.PUBLISHED)

    field = get_object_or_404(
        ResearchField.objects.annotate(
            research_count=Count("research_titles", filter=published, distinct=True),
            paper_count=Count("research_titles__papers", filter=published, distinct=True),
        ),
        slug=slug,
    )

    research_titles = (
        ResearchTitle.objects
        .filter(research_field=field, publication_status=Status.PUBLISHED)
        .select_related("research_field")
        .only(
            "id",
            "title",
            "slug",
            "description",
            "authors",
            "publication_date",
            "created_at",
            "research_field__id",
            "research_field__name",
            "research_field__slug",
        )
        .order_by("-created_at")[:8]
    )

    return render(
        request,
        "research/field_detail.html",
        {
            "field": field,
            "research_titles": research_titles,
            "research_count": field.research_count,
            "paper_count": field.paper_count,
        },
    )


def research_detail(request, slug):
    research = get_object_or_404(
        ResearchTitle.objects.select_related("research_field"),
        slug=slug,
        publication_status=Status.PUBLISHED,
    )

    return render(
        request,
        "research/research_detail.html",
        {
            "research": research,
            "papers": research.papers.all(),
        },
    )


def paper_detail(request, pk):
    paper = get_object_or_404(
        ResearchPaper.objects.select_related(
            "research_title",
            "research_title__research_field",
        ),
        pk=pk,
        research_title__publication_status=Status.PUBLISHED,
    )

    return render(request, "research/paper_detail.html", {"paper": paper})


def paper_file(request, pk):
    paper = get_object_or_404(
        ResearchPaper.objects.select_related("research_title"),
        pk=pk,
        research_title__publication_status=Status.PUBLISHED,
    )

    response = FileResponse(
        paper.document.open("rb"),
        content_type="application/pdf",
    )
    response["Content-Disposition"] = "inline"

    return response


def research_submit(request):
    if request.method == "POST":
        form = ResearchSubmissionForm(request.POST, request.FILES)

        if form.is_valid():
            with transaction.atomic():
                research = form.save(commit=False)
                research.slug = generate_unique_research_slug(research.title)

                if request.user.is_authenticated:
                    research.submitted_by = request.user

                research.publication_status = Status.PENDING
                research.save()

                ResearchPaper.objects.create(
                    research_title=research,
                    abstract=form.cleaned_data["abstract"],
                    document=form.cleaned_data["document"],
                )

            return redirect("research:submission_success")
    else:
        form = ResearchSubmissionForm()

    return render(request, "research/research_submit.html", {"form": form})


def submission_success(request):
    return render(request, "research/submission_success.html")