from django.contrib import admin

from inventory.models import Product, StockLevel, StockMovement


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["id", "sku", "name"]
    search_fields = ["sku", "name"]


@admin.register(StockLevel)
class StockLevelAdmin(admin.ModelAdmin):
    list_display = ["warehouse", "product", "quantity", "expected_quantity", "discrepancy"]
    list_filter = ["warehouse"]
    readonly_fields = ["quantity"]


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ["created_at", "warehouse", "product", "delta", "event", "created_by"]
    list_filter = ["warehouse"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
