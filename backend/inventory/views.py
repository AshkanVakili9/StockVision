from rest_framework import mixins, viewsets

from inventory.models import Product, StockLevel, StockMovement
from inventory.serializers import (
    ProductSerializer,
    StockLevelSerializer,
    StockMovementSerializer,
)
from inventory.services import record_movement


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class StockLevelViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Only expected_quantity is writable; quantity changes through stock movements."""

    queryset = StockLevel.objects.select_related("warehouse", "product")
    serializer_class = StockLevelSerializer
    pagination_class = None  # the dashboard adds up the whole list


class StockMovementViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Stock history. POST records a manual adjustment."""

    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer

    def perform_create(self, serializer):
        serializer.instance = record_movement(user=self.request.user, **serializer.validated_data)
