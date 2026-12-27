from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from detections.models import DetectionEvent
from detections.permissions import HasServiceKey
from detections.serializers import (
    DetectionEventSerializer,
    EventConfirmSerializer,
    EventIngestSerializer,
)
from detections.services import confirm_event, ingest_event, reject_event


class DetectionEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DetectionEvent.objects.select_related("camera__warehouse", "product")
    serializer_class = DetectionEventSerializer

    @extend_schema(
        parameters=[OpenApiParameter("status", enum=DetectionEvent.Status.values, required=False)]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def filter_queryset(self, queryset):
        event_status = self.request.query_params.get("status")
        return queryset.filter(status=event_status) if event_status else queryset

    @extend_schema(request=EventIngestSerializer, responses=DetectionEventSerializer)
    @action(
        detail=False,
        methods=["post"],
        authentication_classes=[],
        permission_classes=[HasServiceKey],
    )
    def ingest(self, request):
        """Called by the AI service with the X-Service-Key header."""
        serializer = EventIngestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event, created = ingest_event(serializer.validated_data)
        return Response(
            DetectionEventSerializer(event).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    @extend_schema(request=EventConfirmSerializer, responses=DetectionEventSerializer)
    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None):
        event = self.get_object()
        serializer = EventConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event = confirm_event(event.pk, user=request.user, **serializer.validated_data)
        return Response(DetectionEventSerializer(event).data)

    @extend_schema(request=None, responses=DetectionEventSerializer)
    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        event = reject_event(self.get_object().pk, user=request.user)
        return Response(DetectionEventSerializer(event).data)
