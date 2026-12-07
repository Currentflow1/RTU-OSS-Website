from django.contrib import admin

from .models import DemographicCategory, DemographicReport, ReportChart, ReportFigure


@admin.register(DemographicCategory)
class DemographicCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    readonly_fields = ("slug",)


class ReportChartInline(admin.StackedInline):
    model = ReportChart
    extra = 0
    fieldsets = (
        (None, {"fields": ("title", "description", "chart_type", "order")}),
        ("Display", {"fields": ("stacked", "full_width", "begin_at_zero", "unit")}),
        ("Data", {"fields": ("labels", "datasets")}),
    )


class ReportFigureInline(admin.TabularInline):
    model = ReportFigure
    extra = 0


@admin.register(DemographicReport)
class DemographicReportAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "period_covered", "is_published", "published_at")
    list_filter = ("is_published", "category", "year")
    search_fields = ("title", "summary", "prepared_by", "data_source")
    readonly_fields = ("slug", "published_at", "created_by", "created_at", "updated_at")
    inlines = [ReportChartInline, ReportFigureInline]
    actions = ["publish_selected", "unpublish_selected"]

    fieldsets = (
        ("Basics", {"fields": ("title", "category", "summary", "period_covered", "year")}),
        ("Details", {"fields": ("prepared_by", "data_source", "methodology", "key_findings")}),
        ("Document", {"fields": ("document",)}),
        ("Publishing", {"fields": ("is_published", "published_at")}),
        ("Record", {
            "classes": ("collapse",),
            "fields": ("slug", "created_by", "created_at", "updated_at"),
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    @admin.action(description="Publish selected reports")
    def publish_selected(self, request, queryset):
        for report in queryset:
            report.is_published = True
            report.save()

    @admin.action(description="Unpublish selected reports")
    def unpublish_selected(self, request, queryset):
        queryset.update(is_published=False)