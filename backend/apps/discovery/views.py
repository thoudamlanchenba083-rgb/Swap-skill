from drf_spectacular.utils import extend_schema
from rest_framework.generics import ListAPIView

from apps.accounts.permissions import IsStudent

from . import services
from .serializers import DiscoverQuerySerializer, DiscoverStudentSerializer


class DiscoverView(ListAPIView):
    """GET /discover/ - find students by skill or name."""

    serializer_class = DiscoverStudentSerializer
    permission_classes = [IsStudent]
    filter_backends = []

    @extend_schema(parameters=[DiscoverQuerySerializer])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        params = DiscoverQuerySerializer(data=self.request.query_params)
        params.is_valid(raise_exception=True)
        return services.discover_students(self.request.user, **params.validated_data)
