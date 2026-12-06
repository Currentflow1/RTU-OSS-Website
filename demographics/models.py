from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class DemographicReport(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True, editable=False)
    summary = models.TextField()
    year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="The year the data refers to.",
    )
    document = models.FileField(
        upload_to="demographics/reports/%Y/",
        validators=[FileExtensionValidator(["pdf"])],
        blank=True,
        help_text="Optional. Leave empty for reports that are charts only.",
    )

    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True, editable=False)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        editable=False,
        on_delete=models.SET_NULL,
        related_name="demographic_reports",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("demographics:report_detail", args=[self.slug])

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or "report"
            slug, counter = base, 2
            while DemographicReport.objects.filter(slug=slug).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug

        if self.is_published and self.published_at is None:
            self.published_at = timezone.now()

        super().save(*args, **kwargs)


class ReportChart(models.Model):
    class ChartType(models.TextChoices):
        LINE = "line", "Line"
        BAR = "bar", "Bar (vertical)"
        HORIZONTAL_BAR = "hbar", "Bar (horizontal)"
        DOUGHNUT = "doughnut", "Doughnut"
        PIE = "pie", "Pie"

    report = models.ForeignKey(
        DemographicReport,
        on_delete=models.CASCADE,
        related_name="charts",
    )
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=300, blank=True)
    chart_type = models.CharField(
        max_length=10,
        choices=ChartType.choices,
        default=ChartType.BAR,
    )
    stacked = models.BooleanField(
        default=False,
        help_text="Stack the series on top of each other (bar charts).",
    )
    full_width = models.BooleanField(default=False)
    begin_at_zero = models.BooleanField(
        default=True,
        help_text="Untick to zoom the value axis into the data range.",
    )
    unit = models.CharField(
        max_length=10,
        blank=True,
        help_text='Shown after values, e.g. "%".',
    )
    labels = models.JSONField(
        default=list,
        help_text='Example: ["AY 2023", "AY 2024"]',
    )
    datasets = models.JSONField(
        default=list,
        help_text='Example: [{"label": "Female", "data": [14523, 14806]}]',
    )
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()

        if not isinstance(self.labels, list) or not self.labels:
            raise ValidationError({"labels": "Provide a non-empty list of labels."})

        if not isinstance(self.datasets, list) or not self.datasets:
            raise ValidationError({"datasets": "Provide at least one series."})

        for series in self.datasets:
            if (
                not isinstance(series, dict)
                or "label" not in series
                or not isinstance(series.get("data"), list)
            ):
                raise ValidationError(
                    {"datasets": 'Each series needs a "label" and a "data" list.'}
                )

            if len(series["data"]) != len(self.labels):
                raise ValidationError(
                    {
                        "datasets": (
                            f"'{series['label']}' has {len(series['data'])} values "
                            f"but there are {len(self.labels)} labels."
                        )
                    }
                )

    @property
    def data_id(self):
        return f"chart-data-{self.pk}"

    @property
    def config(self):
        horizontal = self.chart_type == self.ChartType.HORIZONTAL_BAR

        return {
            "type": "bar" if horizontal else self.chart_type,
            "horizontal": horizontal,
            "stacked": self.stacked,
            "beginAtZero": self.begin_at_zero,
            "unit": self.unit,
            "labels": self.labels,
            "datasets": self.datasets,
        }


class ReportFigure(models.Model):
    report = models.ForeignKey(
        DemographicReport,
        on_delete=models.CASCADE,
        related_name="figures",
    )
    image = models.ImageField(upload_to="demographics/figures/%Y/")
    caption = models.CharField(max_length=255, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.caption or f"Figure {self.pk}"