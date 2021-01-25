"""Platform for sensor integration."""
import logging
from datetime import timedelta

from OctopusAgile import Outgoing

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.typing import HomeAssistantType

from .utils import get_region_code

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(minutes=5)


async def async_setup_entry(
    hass: HomeAssistantType, entry: ConfigEntry, async_add_devices
) -> bool:
    """Setup the three sensors."""
    async_add_devices([PreviousRate(hass), CurrentRate(hass), NextRate(hass)])
    return True


class PreviousRate(Entity):
    """Previous Outgoing Rate Sensor."""

    def __init__(self, hass):
        """Initialize the sensor."""
        self._state = None
        self._hass = hass
        self._attributes = {}
        region_code = get_region_code(hass)
        self.outgoing = Outgoing(region_code)

    @property
    def name(self):
        """Return the name of the sensor."""
        return "Octopus Outgoing Previous Rate"

    @property
    def state(self):
        """Return the state of the sensor."""
        return self._state

    @property
    def unit_of_measurement(self):
        """Return the unit of measurement."""
        return "p/kWh"

    @property
    def device_state_attributes(self):
        """Return the state attributes of the sensor."""
        return self._attributes

    def update(self):
        """Fetch new state data for the sensor.

        This is the only method that should fetch new data for Home Assistant.
        """
        rate = round(self.outgoing.get_previous_rate(), 2)
        self._state = rate


class CurrentRate(Entity):
    """Current Outgoing Rate Sensor."""

    def __init__(self, hass):
        """Initialize the sensor."""
        self._state = None
        self._hass = hass
        self._attributes = {}
        region_code = get_region_code(hass)
        self.out = Outgoing(region_code)

    @property
    def name(self):
        """Return the name of the sensor."""
        return "Octopus Outgoing Current Rate"

    @property
    def state(self):
        """Return the state of the sensor."""
        return self._state

    @property
    def unit_of_measurement(self):
        """Return the unit of measurement."""
        return "p/kWh"

    @property
    def device_state_attributes(self):
        """Return the state attributes of the sensor."""
        return self._attributes

    def update(self):
        """Fetch new state data for the sensor.

        This is the only method that should fetch new data for Home Assistant.
        """
        rate = round(self.out.get_current_rate(), 2)
        self._state = rate


class NextRate(Entity):
    """Next Outgoing Rate Sensor."""

    def __init__(self, hass):
        """Initialize the sensor."""
        self._state = None
        self._hass = hass
        self._attributes = {}
        region_code = get_region_code(hass)
        self.out = Outgoing(region_code)

    @property
    def name(self):
        """Return the name of the sensor."""
        return "Octopus Outgoing Next Rate"

    @property
    def state(self):
        """Return the state of the sensor."""
        return self._state

    @property
    def unit_of_measurement(self):
        """Return the unit of measurement."""
        return "p/kWh"

    @property
    def device_state_attributes(self):
        """Return the state attributes of the sensor."""
        return self._attributes

    def update(self):
        """Fetch new state data for the sensor.

        This is the only method that should fetch new data for Home Assistant.
        """
        rate = round(self.out.get_next_rate(), 2)
        self._state = rate
