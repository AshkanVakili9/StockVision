from django.contrib import admin

from detections.models import DetectionEvent


@admin.register(DetectionEvent)
class DetectionEventAdmin(admin.ModelAdmin):
    """Read-only: confirming or rejecting goes through the API so stock stays in step."""

    list_display = ["occurred_at", "camera", "event_type", "quantity", "product", "status"]
    list_filter = ["status", "event_type", "camera"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
