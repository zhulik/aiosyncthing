"""Tests for System."""

import pytest
import pytest_asyncio
from expects import be_none, equal, expect

from aiosyncthing import Syncthing
from aiosyncthing.exceptions import PingError, SyncthingError, UnauthorizedError, UnknownDeviceError

# pylint: disable=redefined-outer-name


@pytest_asyncio.fixture
def system(syncthing_client):
    """Return system namespace client."""
    return syncthing_client.system


@pytest.mark.asyncio
async def test_ping_happy(system, mock_server):
    """Test happy path."""
    mock_server.get("/rest/system/ping", payload={"ping": "pong"})
    expect(await system.ping()).to(be_none)


@pytest.mark.asyncio
async def test_ping_with_syncthing_namespaced(mock_server):
    """Test happy path."""
    mock_server.get("/syncthing/rest/system/ping", payload={"ping": "pong"})

    async with Syncthing("token", f"{mock_server.url}/syncthing/") as client:
        expect(await client.system.ping()).to(be_none)


@pytest.mark.asyncio
async def test_ping_error(system, mock_server):
    """Test error."""
    mock_server.get("/rest/system/ping", status=500)

    with pytest.raises(PingError):
        await system.ping()


@pytest.mark.asyncio
async def test_ping_unknown_response(system, mock_server):
    """Test error path."""
    mock_server.get("/rest/system/ping", status=200, payload="test")

    with pytest.raises(PingError):
        await system.ping()


@pytest.mark.asyncio
async def test_config_happy(system, mock_server):
    """Test happy path."""
    mock_server.get(
        "/rest/system/config",
        payload={"version": 31, "folders": [], "devices": []},
    )
    expect(await system.config()).to(equal({"version": 31, "folders": [], "devices": []}))


@pytest.mark.asyncio
async def test_config_error(system, mock_server):
    """Test error path."""
    mock_server.get("/rest/system/config", status=500)
    with pytest.raises(SyncthingError):
        await system.ping()


@pytest.mark.asyncio
async def test_status_happy(system, mock_server):
    """Test happy path."""
    mock_server.get(
        "/rest/system/status",
        payload={"alloc": 147081968, "connectionServiceStatus": {}},
    )
    expect(await system.status()).to(equal({"alloc": 147081968, "connectionServiceStatus": {}}))


@pytest.mark.asyncio
async def test_status_error(system, mock_server):
    """Test error path."""
    mock_server.get("/rest/system/status", status=500)
    with pytest.raises(SyncthingError):
        await system.status()


@pytest.mark.asyncio
async def test_status_unauthorized(system, mock_server):
    """Test unauthorized path."""
    mock_server.get("/rest/system/status", status=401)
    with pytest.raises(UnauthorizedError):
        await system.status()


@pytest.mark.asyncio
async def test_status_unknown_exception(system, mocker):
    """Test unknown exception path."""

    def mock_load(*args):
        raise Exception

    mocker.patch(
        "aiosyncthing.API.raw_request",
        mock_load,
    )

    with pytest.raises(SyncthingError):
        await system.status()


@pytest.mark.asyncio
async def test_error_happy(system, mock_server):
    """Test happy path."""
    mock_server.get(
        "/rest/system/error",
        payload={"errors": [{"when": "2014-09-18T12:59:26.549953186+02:00", "message": "This is an error string"}]},
    )
    expect(await system.error()).to(
        equal({"errors": [{"when": "2014-09-18T12:59:26.549953186+02:00", "message": "This is an error string"}]})
    )


@pytest.mark.asyncio
async def test_version_happy(system, mock_server):
    """Test happy path."""
    mock_server.get("/rest/system/version", payload={"version": "v1.7.0"})
    expect(await system.version()).to(equal({"version": "v1.7.0"}))


@pytest.mark.asyncio
async def test_pause_no_arguments_happy(system, mock_server):
    """Test happy path."""
    mock_server.post("/rest/system/pause", headers={"Content-Type": ""})
    expect(await system.pause()).to(be_none)


@pytest.mark.asyncio
async def test_pause_no_arguments_error(system, mock_server):
    """Test error path."""
    mock_server.post("/rest/system/pause", status=500)
    with pytest.raises(SyncthingError):
        await system.pause()


@pytest.mark.asyncio
async def test_pause_happy(system, mock_server):
    """Test happy path."""
    mock_server.post(
        "/rest/system/pause",
        params={"device": "device_id"},
        headers={"Content-Type": ""},
    )
    expect(await system.pause("device_id")).to(be_none)


@pytest.mark.asyncio
async def test_pause_error(system, mock_server):
    """Test error path."""
    mock_server.post("/rest/system/pause", params={"device": "device_id"}, status=500)
    with pytest.raises(SyncthingError):
        await system.pause("device_id")


@pytest.mark.asyncio
async def test_pause_unknown_device(system, mock_server):
    """Test error path."""
    mock_server.post("/rest/system/pause", params={"device": "device_id"}, status=404)
    with pytest.raises(UnknownDeviceError):
        await system.pause("device_id")


@pytest.mark.asyncio
async def test_resume_no_arguments_happy(system, mock_server):
    """Test happy path."""
    mock_server.post("/rest/system/resume", headers={"Content-Type": ""})
    expect(await system.resume()).to(be_none)


@pytest.mark.asyncio
async def test_resume_no_arguments_error(system, mock_server):
    """Test error path."""
    mock_server.post("/rest/system/resume", status=500)
    with pytest.raises(SyncthingError):
        await system.resume()


@pytest.mark.asyncio
async def test_resume_happy(system, mock_server):
    """Test happy path."""
    mock_server.post(
        "/rest/system/resume",
        params={"device": "device_id"},
        headers={"Content-Type": ""},
    )
    expect(await system.resume("device_id")).to(be_none)


@pytest.mark.asyncio
async def test_resume_error(system, mock_server):
    """Test error path."""
    mock_server.post("/rest/system/resume", params={"device": "device_id"}, status=500)
    with pytest.raises(SyncthingError):
        await system.resume("device_id")


@pytest.mark.asyncio
async def test_resume_unknown_device(system, mock_server):
    """Test error path."""
    mock_server.post("/rest/system/resume", params={"device": "device_id"}, status=404)
    with pytest.raises(UnknownDeviceError):
        await system.resume("device_id")


@pytest.mark.asyncio
async def test_connections_happy(system, mock_server):
    """Test happy path."""
    mock_server.get(
        "/rest/system/connections",
        payload={"total": {"inBytesTotal": 9202826, "outBytesTotal": 16220852785}},
    )
    expect(await system.connections()).to(equal({"total": {"inBytesTotal": 9202826, "outBytesTotal": 16220852785}}))


@pytest.mark.asyncio
async def test_connections_error(system, mock_server):
    """Test error path."""
    mock_server.get("/rest/system/connections", status=500)
    with pytest.raises(SyncthingError):
        await system.connections()
