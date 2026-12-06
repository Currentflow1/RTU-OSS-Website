from django.urls import path

from .views import announcements, home, submissions

app_name = "dashboard"

submission_urls = [
    path("submissions/", submissions.submission_list, name="submission_list"),
    path("submissions/<int:pk>/", submissions.submission_detail, name="submission_detail"),
    path("submissions/<int:pk>/approve/", submissions.submission_approve, name="submission_approve"),
    path("submissions/<int:pk>/reject/", submissions.submission_reject, name="submission_reject"),
]

announcement_urls = [
    path("announcements/", announcements.announcement_list, name="announcement_list"),
    path("announcements/create/", announcements.announcement_create, name="announcement_create"),
    path("announcements/<int:pk>/edit/", announcements.announcement_edit, name="announcement_edit"),
    path("announcements/<int:pk>/delete/", announcements.announcement_delete, name="announcement_delete"),
]

urlpatterns = [
    path("", home.index, name="index"),
    *submission_urls,
    *announcement_urls,
]