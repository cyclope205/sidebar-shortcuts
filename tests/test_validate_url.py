"""Adresses acceptees et refusees par le formulaire."""

from __future__ import annotations

import pytest

from custom_components.sidebar_shortcuts import _target_path
from custom_components.sidebar_shortcuts.config_flow import _validate_url


@pytest.mark.parametrize(
    "url",
    [
        "http://192.168.0.38:8123/config/devices",
        "https://my-ha.com/lovelace/0",
        "/config/devices",
        "/lovelace/xceed?edit=1#top",
        "/",
    ],
)
def test_accepted(url):
    _validate_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "",
        "config/devices",
        "./config/devices",
        "../config",
        "//evil.example/x",
        "/\\evil.example",
        "/\t/evil.example",
        "ftp://host/x",
        "javascript:alert(1)",
        "https:///nohost",
    ],
)
def test_rejected(url):
    with pytest.raises(ValueError):
        _validate_url(url)


def test_relative_url_keeps_path_query_and_fragment():
    assert _target_path("/lovelace/xceed?edit=1#top") == "/lovelace/xceed?edit=1#top"
