"""Exchange request endpoints (Phase 6). See docs/ROLES_AND_PERMISSIONS.md section 4.4."""

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response

from apps.accounts.permissions import IsAdmin, IsStudent

from . import services
from .models import ExchangeRequest
from .serializers import (
    CreateRequestSerializer,
    RequestActionSerializer,
    RequestListQuerySerializer,
    RequestSerializer,
)


class RequestListCreateView(GenericAPIView):
    """GET /requests/ (own sent/received) and POST /requests/ (send a request)."""

    serializer_class = RequestSerializer
    permission_classes = [IsStudent]
    filter_backends = []
    queryset = ExchangeRequest.objects.none()

    @extend_schema(
        parameters=[RequestListQuerySerializer],
        responses=RequestSerializer(many=True),
        summary="List my exchange requests",
    )
    def get(self, request):
        params = RequestListQuerySerializer(data=request.query_params)
        params.is_valid(raise_exception=True)
        qs = services.list_requests(
            request.user,
            box=params.validated_data.get("box"),
            status=params.validated_data.get("status"),
        )
        page = self.paginate_queryset(qs)
        return self.get_paginated_response(RequestSerializer(page, many=True).data)

    @extend_schema(
        request=CreateRequestSerializer,
        responses={201: RequestSerializer},
        summary="Send an exchange request",
    )
    def post(self, request):
        body = CreateRequestSerializer(data=request.data)
        body.is_valid(raise_exception=True)
        data = body.validated_data
        obj = services.create_request(
            sender=request.user,
            receiver_id=data["receiver_id"],
            message=data["message"],
            entries=data["exchange_request_skills"],
        )
        return Response(RequestSerializer(obj).data, status=status.HTTP_201_CREATED)


class RequestDetailView(GenericAPIView):
    """GET /requests/{id}/ (participant or admin) and PATCH (accept, reject, cancel)."""

    serializer_class = RequestSerializer
    filter_backends = []
    queryset = ExchangeRequest.objects.none()

    def get_permissions(self):
        if self.request.method == "GET":
            return [(IsStudent | IsAdmin)()]
        return [IsStudent()]

    @extend_schema(responses=RequestSerializer, summary="Get one exchange request")
    def get(self, request, pk):
        obj = services.get_request_for_user(pk, request.user)
        return Response(RequestSerializer(obj).data)

    @extend_schema(
        request=RequestActionSerializer,
        responses=RequestSerializer,
        summary="Accept, reject or cancel a request",
    )
    def patch(self, request, pk):
        body = RequestActionSerializer(data=request.data)
        body.is_valid(raise_exception=True)
        obj = services.apply_action(
            request_id=pk, actor=request.user, action=body.validated_data["action"]
        )
        return Response(RequestSerializer(obj).data)
