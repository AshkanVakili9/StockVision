from rest_framework import serializers

from inventory.models import Product, StockLevel, StockMovement


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "sku", "name", "created_at"]


class StockLevelSerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_sku = serializers.CharField(source="product.sku", read_only=True)
    discrepancy = serializers.IntegerField(read_only=True, allow_null=True)

    class Meta:
        model = StockLevel
        fields = [
            "id",
            "warehouse",
            "warehouse_name",
            "product",
            "product_name",
            "product_sku",
            "quantity",
            "expected_quantity",
            "discrepancy",
            "updated_at",
        ]
        read_only_fields = ["warehouse", "product", "quantity", "updated_at"]


class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = [
            "id",
            "warehouse",
            "product",
            "delta",
            "event",
            "created_by",
            "note",
            "created_at",
        ]
        read_only_fields = ["event", "created_by"]

    def validate_delta(self, value):
        if value == 0:
            raise serializers.ValidationError("Delta cannot be zero.")
        return value
