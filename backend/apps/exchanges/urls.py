from django.urls import path

from .views import RequestDetailView, RequestListCreateView

urlpatterns = [
    path("requests/", RequestListCreateView.as_view(), name="requests"),
    path("requests/<uuid:pk>/", RequestDetailView.as_view(), name="request-detail"),
]
