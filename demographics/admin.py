from django.contrib import admin

from .models import DemographicReport, ReportChart, ReportFigure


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
    list_display = ("title", "year", "is_published", "published_at", "created_at")
    list_filter = ("is_published", "year")
    search_fields = ("title", "summary")
    readonly_fields = ("slug", "published_at", "created_by", "created_at", "updated_at")
    inlines = [ReportChartInline, ReportFigureInline]
    actions = ["publish_selected", "unpublish_selected"]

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