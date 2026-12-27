import uuid

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework.test import APIClient

from inventory.models import Product, StockLevel, StockMovement
from warehouses.models import Camera, Warehouse

pytestmark = pytest.mark.django_db


@pytest.fixture
def product():
    return Product.objects.create(sku="CTN-1", name="Carton")


@pytest.fixture
def camera(product):
    warehouse = Warehouse.objects.create(name="Main")
    return Camera.objects.create(warehouse=warehouse, name="Gate", default_product=product)


@pytest.fixture
def user_client():
    client = APIClient()
    client.force_authenticate(get_user_model().objects.create_user("op", password="pass-12345"))
    return client


def send(settings, camera, event_type="INBOUND", quantity=1, event_id=None, key=None):
    payload = {
        "event_id": str(event_id or uuid.uuid4()),
        "camera_id": camera.id,
        "event_type": event_type,
        "object_type": "carton",
        "quantity": quantity,
        "confidence": 0.94,
        "timestamp": "2026-12-27T10:30:00Z",
    }
    return APIClient().post(
        "/api/events/ingest/",
        payload,
        format="json",
        headers={"X-Service-Key": settings.AI_SERVICE_KEY if key is None else key},
    )


def test_ten_in_three_out_leaves_seven(settings, camera):
    for _ in range(10):
        assert send(settings, camera).status_code == 201
    send(settings, camera, "OUTBOUND", quantity=3)
    assert StockLevel.objects.get().quantity == 7


def test_retried_event_is_counted_once(settings, camera):
    event_id = uuid.uuid4()
    assert send(settings, camera, event_id=event_id).status_code == 201
    assert send(settings, camera, event_id=event_id).status_code == 200
    assert StockLevel.objects.get().quantity == 1


@pytest.mark.parametrize("key", ["", "wrong"])
def test_ingest_needs_the_service_key(settings, camera, key):
    assert send(settings, camera, key=key).status_code == 403
    assert not StockMovement.objects.exists()


def test_event_without_product_waits_for_operator(settings, camera, product, user_client):
    camera.default_product = None
    camera.save()
    event = send(settings, camera, quantity=5).json()
    assert event["status"] == "PENDING"
    assert not StockLevel.objects.exists()
    assert user_client.get("/api/events/?status=PENDING").json()["count"] == 1
    assert user_client.get("/api/events/?status=APPLIED").json()["count"] == 0

    response = user_client.post(
        f"/api/events/{event['id']}/confirm/", {"product": product.id, "quantity": 4}
    )
    assert response.json()["status"] == "APPLIED"
    assert StockLevel.objects.get().quantity == 4


def test_operator_can_correct_then_reject_an_applied_event(settings, camera, user_client):
    other = Product.objects.create(sku="CTN-2", name="Other")
    event = send(settings, camera, quantity=5).json()

    user_client.post(f"/api/events/{event['id']}/confirm/", {"product": other.id, "quantity": 2})
    assert dict(StockLevel.objects.values_list("product__sku", "quantity")) == {
        "CTN-1": 0,
        "CTN-2": 2,
    }

    user_client.post(f"/api/events/{event['id']}/reject/")
    assert StockLevel.objects.get(product=other).quantity == 0


def test_discrepancy_and_read_only_quantity(settings, camera, user_client):
    send(settings, camera, quantity=5)
    level = StockLevel.objects.get()
    response = user_client.patch(
        f"/api/stock-levels/{level.id}/", {"expected_quantity": 6, "quantity": 99}
    )
    assert response.json()["quantity"] == 5
    assert response.json()["discrepancy"] == -1


def test_manual_adjustment_updates_stock(camera, product, user_client):
    response = user_client.post(
        "/api/stock-movements/",
        {"warehouse": camera.warehouse_id, "product": product.id, "delta": -2},
    )
    assert response.status_code == 201
    assert StockLevel.objects.get().quantity == -2


def test_login_returns_a_working_token():
    cache.clear()
    get_user_model().objects.create_user("boss", password="pass-12345")
    client = APIClient()
    assert client.get("/api/stock-levels/").status_code == 401
    token = client.post("/api/auth/login/", {"username": "boss", "password": "pass-12345"}).json()[
        "token"
    ]
    client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
    assert client.get("/api/stock-levels/").status_code == 200
