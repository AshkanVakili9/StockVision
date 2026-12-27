from django.conf import settings
from django.utils.crypto import constant_time_compare
from rest_framework.permissions import BasePermission


class HasServiceKey(BasePermission):
    def has_permission(self, request, view):
        return constant_time_compare(
            request.headers.get("X-Service-Key", ""), settings.AI_SERVICE_KEY
        )
