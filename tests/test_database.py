"""Tests for System."""

import pytest
import pytest_asyncio
from expects import equal, expect

from aiosyncthing.exceptions import UnknownFolderError

# pylint: disable=redefined-outer-name


@pytest_asyncio.fixture
def database(syncthing_client):
    """Return database namespace client."""
    return syncthing_client.database


@pytest.mark.asyncio
async def test_status_happy(database, mock_server):
    """Test happy path."""
    mock_server.get(
        "/rest/db/status",
        params={"folder": "folder-id"},
        payload={"errors": 0, "globalBytes": 0},
    )
    expect(await database.status("folder-id")).to(equal({"errors": 0, "globalBytes": 0}))


@pytest.mark.asyncio
async def test_status_unknown_folder(database, mock_server):
    """Test happy path."""
    mock_server.get("/rest/db/status", params={"folder": "folder-id"}, status=404)
    with pytest.raises(UnknownFolderError):
        await database.status("folder-id")
