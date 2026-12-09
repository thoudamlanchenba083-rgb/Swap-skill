from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import generics, status
from rest_framework.response import Response

from . import services
from .models import SkillCategory, StudentSkill
from .permissions import IsOwner, IsStudent
from .serializers import SkillCategorySerializer, SkillSerializer, StudentSkillSerializer


class CategoryListView(generics.ListAPIView):
    """GET /skills/categories/ - active categories (managed by admins in Django Admin)."""

    serializer_class = SkillCategorySerializer
    queryset = SkillCategory.objects.filter(is_active=True)
    pagination_class = None


class SkillListCreateView(generics.ListCreateAPIView):
    """GET /skills/?q=&category= ; POST /skills/ (case-insensitive get-or-create)."""

    serializer_class = SkillSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        p = self.request.query_params
        return services.list_skills(p.get("q"), p.get("category"))

    @extend_schema(
        parameters=[
            OpenApiParameter("q", str, description="Substring match on skill name"),
            OpenApiParameter("category", str, description="Category UUID or slug"),
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        skill, created = services.get_or_create_skill(
            ser.validated_data["name"], ser.validated_data.get("category")
        )
        out = self.get_serializer(skill).data
        return Response(out, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class MySkillListCreateView(generics.ListCreateAPIView):
    """GET/POST /skills/my/ - the requester's offered/wanted skills."""

    serializer_class = StudentSkillSerializer
    permission_classes = [IsStudent]
    pagination_class = None

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):  # schema generation has no real user
            return StudentSkill.objects.none()
        qs = StudentSkill.objects.filter(student=self.request.user).select_related(
            "skill", "skill__category"
        )
        skill_type = self.request.query_params.get("type")
        return qs.filter(skill_type=skill_type) if skill_type else qs

    @extend_schema(parameters=[OpenApiParameter("type", str, enum=["offered", "wanted"])])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class MySkillDetailView(generics.RetrieveUpdateDestroyAPIView):
    """GET/PATCH/DELETE /skills/my/{id}/ - owner only (others get 403)."""

    serializer_class = StudentSkillSerializer
    permission_classes = [IsStudent, IsOwner]
    queryset = StudentSkill.objects.select_related("skill", "skill__category")
    http_method_names = ["get", "patch", "delete", "head", "options"]
