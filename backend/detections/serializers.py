from rest_framework import serializers

from detections.models import DetectionEvent
from inventory.models import Product
from warehouses.models import Camera


class EventIngestSerializer(serializers.Serializer):
    """Payload sent by the AI service."""

    event_id = serializers.UUIDField()
    camera_id = serializers.PrimaryKeyRelatedField(
        source="camera", queryset=Camera.objects.filter(is_active=True)
    )
    event_type = serializers.ChoiceField(choices=DetectionEvent.Type.choices)
    object_type = serializers.CharField(max_length=50)
    quantity = serializers.IntegerField(min_value=1)
    confidence = serializers.FloatField(min_value=0, max_value=1)
    timestamp = serializers.DateTimeField(source="occurred_at")


class EventConfirmSerializer(serializers.Serializer):
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
    quantity = serializers.IntegerField(min_value=1)


class DetectionEventSerializer(serializers.ModelSerializer):
    camera_name = serializers.CharField(source="camera.name", read_only=True)
    warehouse_name = serializers.CharField(source="camera.warehouse.name", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True, default=None)

    class Meta:
        model = DetectionEvent
        fields = [
            "id",
            "event_id",
            "camera",
            "camera_name",
            "warehouse_name",
            "event_type",
            "object_type",
            "quantity",
            "confidence",
            "occurred_at",
            "received_at",
            "status",
            "product",
            "product_name",
            "reviewed_by",
            "reviewed_at",
        ]
