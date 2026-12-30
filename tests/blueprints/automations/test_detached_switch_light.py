"""Behavior tests for detached-switch-light blueprint."""

from __future__ import annotations

import asyncio

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import async_mock_service

from tests.fixtures.blueprint_inputs import AUTOMATION_INPUTS
from tests.helpers.blueprint_loader import async_load_automation_blueprint

BLUEPRINT = "detached-switch-light.yaml"
DELAY_MS = 300
DOUBLE_PRESS = [{"action": "test.double_press"}]


async def _press(hass: HomeAssistant, *events: str) -> None:
    """Fire presses closer together than the delay, then let the sequence end."""
    for event in events:
        hass.bus.async_fire(event)
        await asyncio.sleep(0.05)
    await hass.async_block_till_done()


async def _setup(hass: HomeAssistant, **overrides):
    """Load the blueprint and return (toggle calls, double press calls)."""
    toggles = async_mock_service(hass, "light", "toggle")
    doubles = async_mock_service(hass, "test", "double_press")
    await async_load_automation_blueprint(
        hass,
        BLUEPRINT,
        {**AUTOMATION_INPUTS[BLUEPRINT], "press_delay": DELAY_MS, **overrides},
    )
    return toggles, doubles


@pytest.mark.behavior
async def test_single_press_toggles(hass_with_entities: HomeAssistant) -> None:
    """One press followed by a pause toggles the light once."""
    hass = hass_with_entities
    toggles, doubles = await _setup(hass, double_press_actions=DOUBLE_PRESS)

    await _press(hass, "test_press_a")

    assert len(toggles) == 1
    assert toggles[0].data["entity_id"] == ["light.test"]
    assert not doubles


@pytest.mark.behavior
@pytest.mark.parametrize("second", ["test_press_a", "test_press_b"])
async def test_two_presses_run_double_action(
    hass_with_entities: HomeAssistant, second: str
) -> None:
    """Two presses, from the same or another source, count as one double press."""
    hass = hass_with_entities
    toggles, doubles = await _setup(hass, double_press_actions=DOUBLE_PRESS)

    await _press(hass, "test_press_a", second)

    assert len(doubles) == 1
    assert not toggles


@pytest.mark.behavior
@pytest.mark.parametrize("presses", [3, 5])
async def test_unmapped_count_does_nothing(
    hass_with_entities: HomeAssistant, presses: int
) -> None:
    """An empty action, or more than 4 presses, calls nothing."""
    hass = hass_with_entities
    toggles, doubles = await _setup(hass, double_press_actions=DOUBLE_PRESS)

    await _press(hass, *["test_press_a"] * presses)

    assert not toggles
    assert not doubles


@pytest.mark.behavior
async def test_no_multi_press_actions_toggles_immediately(
    hass_with_entities: HomeAssistant,
) -> None:
    """With empty 2/3/4 actions every press toggles without waiting."""
    hass = hass_with_entities
    toggles, _ = await _setup(hass, press_delay=3000)

    hass.bus.async_fire("test_press_a")
    await asyncio.sleep(0.05)
    assert len(toggles) == 1

    await _press(hass, "test_press_b")
    assert len(toggles) == 2
