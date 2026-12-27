"""Tests for low level API client."""

import pytest
from expects import equal, expect

from aiosyncthing import Syncthing


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("base_url", "expected_url"),
    [
        ("http://127.0.0.1:8384", "http://127.0.0.1:8384/rest/system/status"),
        ("http://127.0.0.1:8384/", "http://127.0.0.1:8384/rest/system/status"),
        ("https://hass.domain.com", "https://hass.domain.com/rest/system/status"),
        ("https://hass.domain.com/", "https://hass.domain.com/rest/system/status"),
        ("https://domain.com/syncthing", "https://domain.com/syncthing/rest/system/status"),
        ("https://domain.com/syncthing/", "https://domain.com/syncthing/rest/system/status"),
        ("https://domain.com/a/b/syncthing", "https://domain.com/a/b/syncthing/rest/system/status"),
        ("https://domain.com/a/b/syncthing/", "https://domain.com/a/b/syncthing/rest/system/status"),
    ],
)
async def test_raw_request_url_joining(base_url, expected_url, aioresponses):
    """Test that base URLs with and without trailing slashes resolve identically."""
    aioresponses.get(expected_url, payload={"myID": "test-id"})
    async with Syncthing("token", url=base_url) as client:
        expect(client.url).to(equal(base_url))
        expect(await client.system.status()).to(equal({"myID": "test-id"}))
