from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from detections.models import DetectionEvent
from inventory.services import record_movement


def _signed(event, quantity):
    return quantity if event.event_type == DetectionEvent.Type.INBOUND else -quantity


@transaction.atomic
def ingest_event(data):
    """Store an event from the AI service. Returns (event, created)."""
    data = dict(data)
    event, created = DetectionEvent.objects.get_or_create(
        event_id=data.pop("event_id"), defaults=data
    )
    product = event.camera.default_product
    if created and product:
        _apply(event, product, event.quantity)
        event.save()
    return event, created


@transaction.atomic
def confirm_event(event_pk, *, user, product, quantity):
    """Apply an event with the operator's product and quantity, correcting any earlier result."""
    event = DetectionEvent.objects.select_for_update().get(pk=event_pk)
    _undo(event, user)
    event.quantity = quantity
    _apply(event, product, quantity, user)
    _mark_reviewed(event, user)
    return event


@transaction.atomic
def reject_event(event_pk, *, user):
    event = DetectionEvent.objects.select_for_update().get(pk=event_pk)
    _undo(event, user)
    event.status = DetectionEvent.Status.REJECTED
    _mark_reviewed(event, user)
    return event


def _apply(event, product, quantity, user=None):
    record_movement(
        warehouse=event.camera.warehouse,
        product=product,
        delta=_signed(event, quantity),
        event=event,
        user=user,
    )
    event.product = product
    event.status = DetectionEvent.Status.APPLIED


def _undo(event, user):
    """Reverse whatever this event has added so far; history rows are never edited."""
    totals = event.movements.order_by().values("warehouse", "product").annotate(total=Sum("delta"))
    for row in totals:
        if row["total"]:
            movement = event.movements.filter(
                warehouse=row["warehouse"], product=row["product"]
            ).first()
            record_movement(
                warehouse=movement.warehouse,
                product=movement.product,
                delta=-row["total"],
                event=event,
                user=user,
                note="Correction",
            )


def _mark_reviewed(event, user):
    event.reviewed_by = user
    event.reviewed_at = timezone.now()
    event.save()
