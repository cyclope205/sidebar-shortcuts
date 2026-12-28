"""Config flow for Sidebar Shortcuts.

One config entry = one shortcut. Adding another shortcut means adding
another instance of this integration (Settings -> Devices & services ->
Add integration -> Sidebar Shortcuts).
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import selector

from .const import (
    CONF_ICON,
    CONF_LINK_MODE,
    CONF_NAME,
    CONF_URL,
    DEFAULT_ICON,
    DOMAIN,
    LINK_MODE_AUTO,
    LINK_MODE_OPTIONS,
)


def _validate_url(url: str) -> None:
    """Raise ValueError unless the URL is absolute http(s) or host-relative.

    A host-relative URL ("/config/devices") stays on whatever address Home
    Assistant is currently reached from. "//host" is rejected, as are the
    backslashes and control characters browsers can turn into "//host".
    """
    if url.startswith("/"):
        if url.startswith("//") or "\\" in url or not url.isprintable():
            raise ValueError("invalid_url")
        return
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("invalid_url")


def _schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    defaults = defaults or {}
    return vol.Schema(
        {
            vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, "")): str,
            vol.Required(CONF_URL, default=defaults.get(CONF_URL, "")): str,
            vol.Optional(
                CONF_ICON, default=defaults.get(CONF_ICON, DEFAULT_ICON)
            ): selector.IconSelector(selector.IconSelectorConfig(placeholder=DEFAULT_ICON)),
            vol.Optional(
                CONF_LINK_MODE, default=defaults.get(CONF_LINK_MODE, LINK_MODE_AUTO)
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=LINK_MODE_OPTIONS,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                    translation_key=CONF_LINK_MODE,
                )
            ),
        }
    )


class SidebarShortcutsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for a single sidebar shortcut."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            url = user_input[CONF_URL].strip()
            icon = (user_input.get(CONF_ICON) or DEFAULT_ICON).strip() or DEFAULT_ICON
            link_mode = user_input.get(CONF_LINK_MODE, LINK_MODE_AUTO)

            try:
                _validate_url(url)
            except ValueError:
                errors["base"] = "invalid_url"
            else:
                await self.async_set_unique_id(f"{name.lower()}::{url}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=name,
                    data={
                        CONF_NAME: name,
                        CONF_URL: url,
                        CONF_ICON: icon,
                        CONF_LINK_MODE: link_mode,
                    },
                )

        return self.async_show_form(step_id="user", data_schema=_schema(user_input), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> SidebarShortcutsOptionsFlow:
        return SidebarShortcutsOptionsFlow()


class SidebarShortcutsOptionsFlow(config_entries.OptionsFlow):
    """Let the user edit an existing shortcut's name/URL/icon."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}
        entry = self.config_entry

        if user_input is not None:
            name = user_input[CONF_NAME].strip()
            url = user_input[CONF_URL].strip()
            icon = (user_input.get(CONF_ICON) or DEFAULT_ICON).strip() or DEFAULT_ICON
            link_mode = user_input.get(CONF_LINK_MODE, LINK_MODE_AUTO)

            try:
                _validate_url(url)
            except ValueError:
                errors["base"] = "invalid_url"
            else:
                # Garde l'unique_id aligne sur nom/URL (il en est derive dans
                # async_step_user). Si une autre entree possede deja ce nouvel
                # id, on conserve l'actuel plutot que de creer un conflit.
                new_unique_id = f"{name.lower()}::{url}"
                clash = self.hass.config_entries.async_entry_for_domain_unique_id(
                    entry.domain, new_unique_id
                )
                unique_id_kwargs: dict[str, Any] = {}
                if clash is None or clash.entry_id == entry.entry_id:
                    unique_id_kwargs["unique_id"] = new_unique_id
                self.hass.config_entries.async_update_entry(
                    entry,
                    title=name,
                    data={
                        CONF_NAME: name,
                        CONF_URL: url,
                        CONF_ICON: icon,
                        CONF_LINK_MODE: link_mode,
                    },
                    **unique_id_kwargs,
                )
                return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="init",
            data_schema=_schema(user_input or dict(entry.data)),
            errors=errors,
        )
