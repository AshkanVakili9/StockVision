from datetime import timedelta
from uuid import uuid4

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from detections.services import ingest_event
from inventory.models import Product, StockLevel
from warehouses.models import Camera, Warehouse


class Command(BaseCommand):
    help = "Fill an empty database with sample data, so the dashboard has something to show."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo only runs with DJANGO_DEBUG=true.")
        if Warehouse.objects.exists() or Product.objects.exists():
            raise CommandError("The database already has data; nothing was changed.")

        warehouse = Warehouse.objects.create(name="انبار مرکزی", address="تهران")
        tea = Product.objects.create(sku="TEA-01", name="کارتن چای")
        rice = Product.objects.create(sku="RICE-01", name="کارتن برنج")
        Product.objects.create(sku="OIL-01", name="کارتن روغن")
        tea_gate = Camera.objects.create(warehouse=warehouse, name="در ۱", default_product=tea)
        rice_gate = Camera.objects.create(warehouse=warehouse, name="در ۲", default_product=rice)
        shared_gate = Camera.objects.create(warehouse=warehouse, name="بارگیری")

        now = timezone.now()
        for minutes_ago, camera, event_type, quantity in [
            (90, tea_gate, "INBOUND", 10),
            (70, rice_gate, "INBOUND", 24),
            (40, tea_gate, "OUTBOUND", 3),
            (25, rice_gate, "OUTBOUND", 6),
            (10, shared_gate, "INBOUND", 5),
            (4, shared_gate, "OUTBOUND", 2),
        ]:
            ingest_event(
                {
                    "event_id": uuid4(),
                    "camera": camera,
                    "event_type": event_type,
                    "object_type": "carton",
                    "quantity": quantity,
                    "confidence": 0.93,
                    "occurred_at": now - timedelta(minutes=minutes_ago),
                }
            )

        # Tea matches the books (7); rice is two short (18 counted, 20 expected).
        StockLevel.objects.filter(product=tea).update(expected_quantity=7)
        StockLevel.objects.filter(product=rice).update(expected_quantity=20)
        self.stdout.write(self.style.SUCCESS("Sample data created."))
