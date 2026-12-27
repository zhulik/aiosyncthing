"""Tests for low level API client."""

from unittest.mock import AsyncMock

import aiohttp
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
async def test_raw_request_url_joining(base_url, expected_url, mocker):
    """Test that base URLs with and without trailing slashes resolve identically."""
    response = AsyncMock()
    response.headers = {"Content-Type": "application/json"}
    response.raise_for_status = mocker.Mock()
    response.json = AsyncMock(return_value={"myID": "test-id"})

    ctx = AsyncMock()
    ctx.__aenter__ = AsyncMock(return_value=response)
    ctx.__aexit__ = AsyncMock(return_value=False)

    request_mock = mocker.patch.object(aiohttp.ClientSession, "request", return_value=ctx)
    async with Syncthing("token", url=base_url) as client:
        expect(client.url).to(equal(base_url))
        expect(await client.system.status()).to(equal({"myID": "test-id"}))

    expect(str(request_mock.call_args.args[1])).to(equal(expected_url))
