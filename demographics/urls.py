from django.urls import path

from . import views

app_name = "demographics"

urlpatterns = [
    path("", views.report_list, name="report_list"),
    path("categories/<slug:slug>/", views.category_detail, name="category_detail"),
    path("reports/<slug:slug>/", views.report_detail, name="report_detail"),
    path("reports/<slug:slug>/file/", views.report_file, name="report_file"),
]