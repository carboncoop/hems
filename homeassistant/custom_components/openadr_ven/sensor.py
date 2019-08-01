import logging
from datetime import timedelta

from . import const
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.typing import HomeAssistantType

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(seconds=1000)


async def async_setup_entry(
    hass: HomeAssistantType, entry: ConfigEntry, async_add_devices
) -> bool:
    _LOGGER.info("in the sensor plat form async setup entry")
    dom_data = hass.data.get(const.DOMAIN)
    oadr_client = dom_data.get(const.DATA_CLIENT)
    oadr_client.main_process_loop()

    if oadr_client:
        async_add_devices([VENConnectedSensor(hass, oadr_client)])


class VENConnectedSensor(Entity):
    def __init__(self, hass, client):
        self._name = "VEN Sensor"
        self._state = None
        self._client = client
        self.last_poll = None
        self._attributes = {}

    @property
    def name(self):
        """Return the name of the sensor."""
        return self._name

    @property
    def state(self):
        return self._state

    @property
    def device_state_attributes(self):
        """Return device specific state attributes."""
        return self._attributes

    def update(self):
        _LOGGER.info("client: %s", self._client)
        self._client.send_oadr_poll()
        active_events = self._client.active_events()

        self._state = self._client.ven_online
        events = {}
        _LOGGER.info("Active Events:")
        for event in active_events:
            _LOGGER.info(str(event))
            events[event.event_id] = str(event)
        self._attributes = {"active events": events}
