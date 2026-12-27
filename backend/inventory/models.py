from django.conf import settings
from django.db import models


class Product(models.Model):
    sku = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.sku})"


class StockLevel(models.Model):
    """Current stock of one product in one warehouse. Only inventory.services changes quantity."""

    warehouse = models.ForeignKey("warehouses.Warehouse", on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    # Can go below zero when the cameras miss an inbound carton; that is a discrepancy to show,
    # not a reason to reject the event.
    quantity = models.IntegerField(default=0)
    # What the books say. Null until someone enters it.
    expected_quantity = models.PositiveIntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["warehouse", "product"]
        constraints = [
            models.UniqueConstraint(fields=["warehouse", "product"], name="unique_stock_level"),
        ]

    def __str__(self):
        return f"{self.product} @ {self.warehouse}: {self.quantity}"

    @property
    def discrepancy(self):
        if self.expected_quantity is None:
            return None
        return self.quantity - self.expected_quantity


class StockMovement(models.Model):
    """Append-only history of every stock change."""

    warehouse = models.ForeignKey("warehouses.Warehouse", on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    delta = models.IntegerField()
    event = models.ForeignKey(
        "detections.DetectionEvent",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="movements",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True
    )
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.delta:+d} {self.product} @ {self.warehouse}"
