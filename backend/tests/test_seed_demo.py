import pytest
from django.core.management import CommandError, call_command

from detections.models import DetectionEvent
from inventory.models import StockLevel

pytestmark = pytest.mark.django_db


def test_seed_shows_every_dashboard_state(settings):
    settings.DEBUG = True
    call_command("seed_demo")
    assert {level.discrepancy for level in StockLevel.objects.all()} == {0, -2}
    assert DetectionEvent.objects.filter(status="PENDING").count() == 2


def test_seed_never_touches_existing_data(settings):
    settings.DEBUG = True
    call_command("seed_demo")
    with pytest.raises(CommandError):
        call_command("seed_demo")
    assert DetectionEvent.objects.count() == 6


def test_seed_refuses_to_run_in_production(settings):
    settings.DEBUG = False
    with pytest.raises(CommandError):
        call_command("seed_demo")
