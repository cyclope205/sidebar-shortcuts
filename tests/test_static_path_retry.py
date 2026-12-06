"""Un echec d'enregistrement du fichier JS ne doit pas bloquer les essais suivants."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.sidebar_shortcuts import DOMAIN, _async_register_static_path


def _hass(side_effect=None):
    hass = MagicMock()
    hass.data = {}
    hass.http.async_register_static_paths = AsyncMock(side_effect=side_effect)
    return hass


def test_success_registers_once():
    hass = _hass()
    asyncio.run(_async_register_static_path(hass))
    asyncio.run(_async_register_static_path(hass))
    assert hass.http.async_register_static_paths.await_count == 1
    assert hass.data[DOMAIN]["_static_registered"] is True


def test_failure_clears_marker_so_next_call_retries():
    hass = _hass(side_effect=RuntimeError("boom"))
    with pytest.raises(RuntimeError):
        asyncio.run(_async_register_static_path(hass))
    assert not hass.data[DOMAIN].get("_static_registered")
    hass.http.async_register_static_paths = AsyncMock()
    asyncio.run(_async_register_static_path(hass))
    assert hass.http.async_register_static_paths.await_count == 1
