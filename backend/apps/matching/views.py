from drf_spectacular.utils import extend_schema
from rest_framework.generics import ListAPIView

from apps.accounts.permissions import IsStudent

from . import services
from .serializers import MatchQuerySerializer, MatchSerializer


class MatchListView(ListAPIView):
    """GET /matches/ - ranked skill-exchange matches (reciprocal first)."""

    serializer_class = MatchSerializer
    permission_classes = [IsStudent]
    filter_backends = []

    @extend_schema(parameters=[MatchQuerySerializer])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return []
        params = MatchQuerySerializer(data=self.request.query_params)
        params.is_valid(raise_exception=True)
        name = params.validated_data["skill"]
        skill = services.resolve_skill_filter(name) if name else None
        if name and skill is None:
            return []  # unknown skill: nothing can match
        return services.get_matches(self.request.user, skill)
