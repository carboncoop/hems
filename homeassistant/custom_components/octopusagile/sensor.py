"""Platform for sensor integration."""
import logging
from datetime import datetime, timedelta

from OctopusAgile import Agile

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.typing import HomeAssistantType

from .utils import get_region_code

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(minutes=5)


async def async_setup_entry(
    hass: HomeAssistantType, entry: ConfigEntry, async_add_devices
) -> bool:
    """Set up the three sensors."""
    async_add_devices(
        [PreviousRate(hass), CurrentRate(hass), NextRate(hass), CheapestHour(hass)]
    )
    return True


class PreviousRate(Entity):
    """Previous Rate Sensor."""

    def __init__(self, hass):
        """Initialize the sensor."""
        self._state = None
        self._hass = hass
        self._attributes = {}
        region_code = get_region_code(hass)
        self.myrates = Agile(region_code)

    @property
    def name(self):
        """Return the name of the sensor."""
        return "Octopus Agile Previous Rate"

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
        rate = round(self.myrates.get_previous_rate(), 2)
        self._state = rate


class CurrentRate(Entity):
    """Representation of a Sensor."""

    def __init__(self, hass):
        """Initialize the sensor."""
        self._state = None
        self._hass = hass
        self._attributes = {}
        region_code = get_region_code(hass)
        self.myrates = Agile(region_code)

    @property
    def name(self):
        """Return the name of the sensor."""
        return "Octopus Agile Current Rate"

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
        rate = round(self.myrates.get_current_rate(), 2)
        self._state = rate


class NextRate(Entity):
    """Representation of a Sensor."""

    def __init__(self, hass):
        """Initialize the sensor."""
        self._state = None
        self._hass = hass
        self._attributes = {}
        region_code = get_region_code(hass)
        self.myrates = Agile(region_code)

    @property
    def name(self):
        """Return the name of the sensor."""
        return "Octopus Agile Next Rate"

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
        rate = round(self.myrates.get_next_rate(), 2)
        self._state = rate


class CheapestHour(BinarySensorEntity):
    """Is on when it's currently the cheapest hour."""

    def __init__(self, hass):
        """Initialize the sensor."""
        self._state = None
        self._hass = hass
        self._attributes = {}

    @property
    def name(self):
        """Return the name of the sensor."""
        return "True when it's the cheapest hour of Octopus energy"

    @property
    def state(self):
        """Return the state of the sensor."""
        return self._state

    @property
    def is_on(self):
        """Return true if an event is in progress."""
        return self._state

    # @property
    # def device_state_attributes(self):
    #     """Return the state attributes of the sensor."""
    #     return self._attributes

    def update(self):
        """Fetch new state data for the sensor.

        This is the only method that should fetch new data for Home Assistant.
        """
        rates = self._hass.states.get("octopusagile.rates").attributes
        index = list(rates.values()).index(min(*rates.values()))

        shortest_time = datetime.isoparse(list(rates.keys())[index])
        self._state = (
            datetime.now >= shortest_time
            and datetime.now < shortest_time + timedelta(hours=1)
        )
