from django.db import models


class Warehouse(models.Model):
    name = models.CharField(max_length=120, unique=True)
    address = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Camera(models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.PROTECT, related_name="cameras")
    name = models.CharField(max_length=120)
    # A detected carton says nothing about its SKU. If only one product passes this camera, set it
    # here and events update the stock automatically; otherwise an operator picks the product.
    default_product = models.ForeignKey(
        "inventory.Product", on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["warehouse", "name"]
        constraints = [
            models.UniqueConstraint(fields=["warehouse", "name"], name="unique_camera_name"),
        ]

    def __str__(self):
        return f"{self.warehouse} / {self.name}"
