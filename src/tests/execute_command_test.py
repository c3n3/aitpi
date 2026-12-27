import json

import pytest

from aitpi.src import aitpi


@pytest.fixture
def registry(tmp_path, monkeypatch):
    monkeypatch.setattr(aitpi.router, "_consumers", {})
    monkeypatch.setattr(aitpi.CommandRegistry, "_registries", [])
    monkeypatch.setattr(aitpi, "_initRegistry", False)
    commands = [
        {"id": "1", "name": "play", "input_type": "button", "type": "normal"},
        {"id": "1", "name": "volume", "input_type": "encoder", "type": "normal"},
    ]
    path = tmp_path / "commands.json"
    path.write_text(json.dumps(commands))
    aitpi.addRegistry(str(path))
    return commands


def test_execute_without_input_mapping(registry):
    received = []
    aitpi.router.addConsumer("1", received.append)

    assert aitpi.executeCommand("1", "play")
    assert aitpi.executeCommand("1", "play", aitpi.BUTTON_RELEASE)
    assert aitpi.executeCommand("1", "volume", aitpi.ENCODER_LEFT)

    assert [msg.event for msg in received] == [
        aitpi.BUTTON_PRESS, aitpi.BUTTON_RELEASE, aitpi.ENCODER_LEFT
    ]
    assert [msg.attributes for msg in received] == [registry[0], registry[0], registry[1]]
    assert all(isinstance(msg, aitpi.InputMessage) for msg in received)


def test_execute_requires_matching_id_and_name(registry):
    received = []
    aitpi.router.addConsumer(["1", "2"], received.append)

    assert not aitpi.executeCommand("1", "unknown")
    assert not aitpi.executeCommand("2", "play")
    assert received == []


def test_execute_registered_command_without_consumer(registry):
    assert aitpi.executeCommand("1", "play")
