import socket

import pytest

from mitmproxy.addons import boringfail as boringfail_addon
from mitmproxy_mcp.core import server
from mitmproxy_mcp.core.server import MitmController


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def controller(monkeypatch):
    ctl = MitmController()
    monkeypatch.setattr(server, "controller", ctl)
    return ctl


@pytest.mark.asyncio
async def test_boringfail_off_by_default(controller):
    result = await server.start_proxy(port=_free_port())
    try:
        assert controller.running, result
        assert controller.master.options.boringfail is False
    finally:
        await controller.stop()


@pytest.mark.asyncio
async def test_boringfail_enabled_per_call(controller):
    result = await server.start_proxy(port=_free_port(), boringfail=True)
    try:
        assert controller.running, result
        assert controller.master.options.boringfail is True
    finally:
        await controller.stop()


@pytest.mark.asyncio
async def test_boringfail_default_and_explicit_false(controller):
    controller.default_boringfail = True
    result = await server.start_proxy(port=_free_port(), boringfail=False)
    try:
        assert controller.running, result
        assert controller.master.options.boringfail is False
    finally:
        await controller.stop()


@pytest.mark.asyncio
async def test_boringfail_default_applies_without_argument(controller):
    controller.default_boringfail = True
    result = await server.start_proxy(port=_free_port())
    try:
        assert controller.running, result
        assert controller.master.options.boringfail is True
    finally:
        await controller.stop()


@pytest.mark.asyncio
async def test_boringfail_refused_without_patched_build(controller, monkeypatch):
    # Simulate an unpatched mitmproxy build: the addon never registers the option.
    monkeypatch.setattr(boringfail_addon.Boringfail, "load", lambda self, loader: None)

    result = await server.start_proxy(port=_free_port(), boringfail=True)

    assert "no boringfail option" in result
    assert not controller.running
    assert controller.master is None
