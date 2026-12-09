from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

api_v1 = [
    path("", include("apps.accounts.urls")),
    path("", include("apps.profiles.urls")),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]

# Phase 2 contract paths kept as aliases for the OpenAPI schema and Swagger UI.

urlpatterns = [
    path("api/v1/", include("apps.skills.urls")),
    path("api/v1/", include("apps.discovery.urls")),
    path("api/v1/", include("apps.matching.urls")),
    path("api/v1/", include("apps.exchanges.urls")),
    path("django-admin/", admin.site.urls),
    path("api/v1/", include(api_v1)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema-root"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema-root"), name="docs-root"),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
