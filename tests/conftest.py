"""Test helper functions."""

import pytest_asyncio
from aiohttp import web
from aiohttp.test_utils import TestServer

from aiosyncthing import Syncthing


class MockServer:
    """Minimal aiohttp TestServer wrapper for stubbing Syncthing HTTP responses."""

    def __init__(self, server: TestServer):
        """Initialize wrapper around a running TestServer."""
        self._server = server
        self._responses: dict[tuple[str, str, tuple[tuple[str, str], ...]], list[web.Response]] = {}

    @property
    def url(self) -> str:
        """Return base URL of the running test server."""
        return str(self._server.make_url("/")).rstrip("/")

    def _add(self, method, path, *, payload=None, status=200, headers=None, params=None):
        query = tuple(sorted((params or {}).items()))
        if payload is not None:
            response = web.json_response(payload, status=status, headers=headers)
        else:
            response = web.Response(status=status, headers=headers)
        self._responses.setdefault((method, path, query), []).append(response)

    def get(self, path, *, payload=None, status=200, headers=None, params=None):
        """Register a GET response."""
        self._add("GET", path, payload=payload, status=status, headers=headers, params=params)

    def post(self, path, *, payload=None, status=200, headers=None, params=None):
        """Register a POST response."""
        self._add("POST", path, payload=payload, status=status, headers=headers, params=params)

    async def handle(self, request: web.Request) -> web.StreamResponse:
        """Dispatch registered stub response for an incoming request."""
        key = (request.method, request.path, tuple(sorted(request.query.items())))
        queue = self._responses.get(key)
        if not queue:
            return web.Response(status=404, text=f"No mock registered for {key}")
        return queue.pop(0)


@pytest_asyncio.fixture
async def mock_server():
    """Yield a running MockServer."""
    app = web.Application()
    server = TestServer(app)
    mock = MockServer(server)
    app.router.add_route("*", "/{tail:.*}", mock.handle)
    async with server:
        yield mock


@pytest_asyncio.fixture
async def syncthing_client(mock_server):
    """Yield a Syncthing client pointed at mock_server."""
    async with Syncthing("token", url=mock_server.url) as client:
        yield client
