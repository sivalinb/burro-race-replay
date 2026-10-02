"""Run with BURRO_TEST_LEGACY=1 to demonstrate the intentionally seeded defect."""
import os
from burro.engine import reconcile
from burro.scenarios import flagship


def test_no_false_closure_at_runner_return():
    legacy = os.environ.get("BURRO_TEST_LEGACY") == "1"
    assert reconcile(flagship(), 160, legacy=legacy).status == "OPEN", "Animal return remains unconfirmed"
