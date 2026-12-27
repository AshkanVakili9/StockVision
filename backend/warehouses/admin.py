from django.contrib import admin

from warehouses.models import Camera, Warehouse


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "address"]


@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "warehouse", "default_product", "is_active"]
    list_filter = ["warehouse", "is_active"]
