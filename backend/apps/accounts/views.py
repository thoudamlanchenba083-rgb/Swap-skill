"""Health-check and Day-0 auth stub views."""
from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckSerializer(serializers.Serializer):
    """Schema serializer for health check response."""

    status = serializers.CharField()
    database = serializers.CharField()


class HealthCheckView(APIView):
    """Public health check verifying Django and database connectivity."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        summary="Health check",
        responses={200: HealthCheckSerializer, 503: HealthCheckSerializer},
        tags=["System"],
    )
    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            return Response({"status": "ok", "database": "ok"}, status=status.HTTP_200_OK)
        except Exception:
            return Response(
                {"status": "degraded", "database": "error"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
