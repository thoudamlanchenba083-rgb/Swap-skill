from django.urls import path

from . import views

urlpatterns = [
    path("skills/categories/", views.CategoryListView.as_view(), name="skill-categories"),
    path("skills/my/", views.MySkillListCreateView.as_view(), name="my-skills"),
    path("skills/my/<uuid:pk>/", views.MySkillDetailView.as_view(), name="my-skill-detail"),
    path("skills/", views.SkillListCreateView.as_view(), name="skills"),
]
