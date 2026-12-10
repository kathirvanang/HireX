from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    # Django Admin
    path("admin/", admin.site.urls),

    # Main API
    path("api/", include("api.urls")),

    # Resume APIs
    path("api/resumes/", include("resumes.urls")),

    # Authentication and Profile APIs
    path("api/auth/", include("accounts.urls")),

    # Job APIs
    path("api/jobs/", include("jobs.urls")),
]