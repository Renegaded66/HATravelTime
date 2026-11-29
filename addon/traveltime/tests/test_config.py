"""Regression tests for the add-on configuration.

Supervisor 2026.11 validates ``config.yaml`` strictly.  A boolean ``watchdog``
is rejected with::

    Can't read .../config.yaml: expected string or buffer for dictionary
    value @ data['watchdog']. Got True

When that happens the Supervisor drops the whole add-on from the store, port
6730 stays closed and every integration entry ends up in ``setup_retry`` with
"Add-on nicht erreichbar".  The watchdog therefore has to stay a URL string and
``/health`` has to exist in the add-on.
"""

from __future__ import annotations

from pathlib import Path
import sys

import yaml

ADDON_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ADDON_DIR))

from main import VERSION, app  # noqa: E402

CONFIG = yaml.safe_load((ADDON_DIR / "config.yaml").read_text(encoding="utf-8"))


def test_watchdog_is_a_url_string():
    watchdog = CONFIG["watchdog"]

    assert isinstance(watchdog, str)
    assert watchdog.startswith(("http://", "https://", "tcp://"))
    assert "[HOST]" in watchdog
    assert "[PORT:6730]" in watchdog


def test_watchdog_targets_the_health_endpoint():
    assert CONFIG["watchdog"] == "http://[HOST]:[PORT:6730]/health"
    assert "/health" in {rule.rule for rule in app.url_map.iter_rules()}


def test_addon_version_matches_the_health_response():
    assert CONFIG["version"] == VERSION


def test_addon_keeps_host_networking_on_port_6730():
    assert CONFIG["slug"] == "travel_time"
    assert CONFIG["host_network"] is True
    assert CONFIG["ports"] == {"6730/tcp": 6730}
