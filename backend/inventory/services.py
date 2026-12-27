from django.db import transaction
from django.db.models import F

from inventory.models import StockLevel, StockMovement


@transaction.atomic
def record_movement(*, warehouse, product, delta, event=None, user=None, note=""):
    """Change stock and write the matching history row together."""
    movement = StockMovement.objects.create(
        warehouse=warehouse, product=product, delta=delta, event=event, created_by=user, note=note
    )
    level, _ = StockLevel.objects.get_or_create(warehouse=warehouse, product=product)
    level.quantity = F("quantity") + delta
    level.save(update_fields=["quantity", "updated_at"])
    return movement
