from django.urls import path

from . import views

urlpatterns = [
    path("profiles/me/", views.MyProfileView.as_view(), name="profile-me"),
    path("profiles/me/avatar/", views.AvatarUploadView.as_view(), name="profile-avatar"),
    path("profiles/<uuid:pk>/", views.PublicProfileView.as_view(), name="profile-public"),
]
