from django.db import connection
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import services
from .serializers import (
    ChangePasswordSerializer,
    DetailSerializer,
    EmailSerializer,
    LoginSerializer,
    LogoutSerializer,
    PasswordResetConfirmSerializer,
    RegisterResponseSerializer,
    RegisterSerializer,
    TokenSerializer,
)


class PublicAPIView(APIView):
    """Public endpoint: no authentication, so a stale/invalid Authorization header on a
    login or register call cannot turn into a 401."""

    authentication_classes: list = []
    permission_classes = [permissions.AllowAny]


class HealthView(PublicAPIView):
    throttle_classes: list = []

    @extend_schema(
        responses=inline_serializer(
            "Health", {"status": serializers.CharField(), "database": serializers.CharField()}
        )
    )
    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            return Response({"status": "ok", "database": "ok"})
        except Exception:
            return Response(
                {"status": "error", "database": "unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


class RegisterView(PublicAPIView):
    throttle_scope = "auth_register"

    @extend_schema(request=RegisterSerializer, responses={201: RegisterResponseSerializer})
    def post(self, request):
        ser = RegisterSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = services.register_student(**ser.validated_data)
        return Response(
            {
                "id": user.id,
                "email": user.email,
                "detail": "Account created. Check your email to verify your address.",
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyEmailView(PublicAPIView):
    throttle_scope = "auth_email"

    @extend_schema(request=TokenSerializer, responses={200: DetailSerializer})
    def post(self, request):
        ser = TokenSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        services.verify_email(ser.validated_data["token"])
        return Response({"detail": "Email verified. You can now use SkillSwap."})


class LoginView(TokenObtainPairView):
    authentication_classes: list = []
    permission_classes = [permissions.AllowAny]
    serializer_class = LoginSerializer
    throttle_scope = "auth_login"


class RefreshView(TokenRefreshView):
    authentication_classes: list = []
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth_refresh"


class LogoutView(APIView):
    @extend_schema(request=LogoutSerializer, responses={200: DetailSerializer})
    def post(self, request):
        ser = LogoutSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        services.blacklist_refresh_token(request.user, ser.validated_data["refresh"])
        return Response({"detail": "Logged out."})


class PasswordResetView(PublicAPIView):
    throttle_scope = "auth_email"

    @extend_schema(request=EmailSerializer, responses={200: DetailSerializer})
    def post(self, request):
        ser = EmailSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        services.request_password_reset(ser.validated_data["email"])
        # Uniform response to avoid revealing which emails are registered.
        return Response({"detail": "If that email is registered, a reset link has been sent."})


class PasswordResetConfirmView(PublicAPIView):
    throttle_scope = "auth_email"

    @extend_schema(request=PasswordResetConfirmSerializer, responses={200: DetailSerializer})
    def post(self, request):
        ser = PasswordResetConfirmSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        services.confirm_password_reset(ser.validated_data["token"], ser.validated_data["password"])
        return Response({"detail": "Password updated. Please log in."})


class ChangePasswordView(APIView):
    throttle_scope = "auth_password"

    @extend_schema(request=ChangePasswordSerializer, responses={200: DetailSerializer})
    def post(self, request):
        ser = ChangePasswordSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        services.change_password(
            request.user,
            ser.validated_data["current_password"],
            ser.validated_data["new_password"],
        )
        return Response({"detail": "Password changed. Please log in again."})
