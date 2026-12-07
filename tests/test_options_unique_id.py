"""L'edition par les options doit garder l'unique_id coherent avec nom/URL."""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock

from custom_components.sidebar_shortcuts.config_flow import SidebarShortcutsOptionsFlow


def _flow(clash=None):
    entry = MagicMock()
    entry.entry_id = "e1"
    entry.domain = "sidebar_shortcuts"
    flow = SidebarShortcutsOptionsFlow()
    flow.hass = MagicMock()
    flow.hass.config_entries.async_entry_for_domain_unique_id.return_value = clash
    flow.hass.config_entries.async_update_entry = MagicMock()
    flow.__class__.config_entry = property(lambda self: entry)
    return flow


def test_edit_updates_unique_id():
    flow = _flow()
    asyncio.run(flow.async_step_init({"name": "New", "url": "https://new.example"}))
    kwargs = flow.hass.config_entries.async_update_entry.call_args.kwargs
    assert kwargs["unique_id"] == "new::https://new.example"
    assert kwargs["title"] == "New"


def test_edit_keeps_data_and_old_unique_id_if_taken_by_other_entry():
    other = MagicMock()
    other.entry_id = "e2"
    flow = _flow(clash=other)
    asyncio.run(flow.async_step_init({"name": "New", "url": "https://new.example"}))
    kwargs = flow.hass.config_entries.async_update_entry.call_args.kwargs
    assert "unique_id" not in kwargs
    assert kwargs["data"]["name"] == "New"
