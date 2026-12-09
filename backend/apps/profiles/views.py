from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts import services as account_services
from apps.accounts.permissions import IsAdmin, IsStudent, get_current_student
from apps.accounts.serializers import DetailSerializer

from . import services
from .serializers import AvatarUploadSerializer, OwnProfileSerializer, PublicProfileSerializer


class MyProfileView(APIView):
    """GET/PATCH/DELETE /profiles/me/ (students only; admins have no student profile)."""

    permission_classes = [IsStudent]

    @extend_schema(responses=OwnProfileSerializer)
    def get(self, request):
        profile = get_current_student(request)
        return Response(OwnProfileSerializer(profile).data)

    @extend_schema(request=OwnProfileSerializer, responses=OwnProfileSerializer)
    def patch(self, request):
        profile = get_current_student(request)
        ser = OwnProfileSerializer(profile, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        # Phase 5 hook: college_preference changes must invalidate the matching cache.
        return Response(ser.data)

    @extend_schema(responses={200: DetailSerializer})
    def delete(self, request):
        get_current_student(request)
        account_services.deactivate_account(request.user)
        return Response({"detail": "Account deactivated."}, status=status.HTTP_200_OK)


class AvatarUploadView(APIView):
    permission_classes = [IsStudent]
    parser_classes = [MultiPartParser, FormParser]
    throttle_scope = "avatar_upload"

    @extend_schema(
        request={"multipart/form-data": AvatarUploadSerializer}, responses=OwnProfileSerializer
    )
    def post(self, request):
        profile = get_current_student(request)
        upload = request.FILES.get("avatar")
        if upload is None:
            from rest_framework.exceptions import ValidationError

            raise ValidationError({"avatar": ["No file was submitted."]})
        profile = services.set_avatar(profile, upload)
        return Response(OwnProfileSerializer(profile).data)


class PublicProfileView(APIView):
    """GET /profiles/{id}/ — any authenticated student or admin; private fields hidden."""

    def get_permissions(self):
        return [IsStudent()] if not IsAdmin().has_permission(self.request, self) else [IsAdmin()]

    @extend_schema(responses=PublicProfileSerializer)
    def get(self, request, pk):
        profile = services.get_visible_profile(pk)
        if profile is None:
            raise NotFound("Profile not found.")
        return Response(PublicProfileSerializer(profile).data)
