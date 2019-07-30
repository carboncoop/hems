import logging
from homeassistant.helpers.entity import Entity
from .const import DOMAIN
from .const import DATA_CLIENT
from .const import CLIENT_CERT
from .const import CONF_APP_KEY
from .const import DATA_CLIENT
from .const import LOG_XML
from .const import OPT_IN_DEFAULT_DECISION
from .const import OPT_IN_TIMEOUT_SECS
from .const import POLL_INTERVAL_SECS
from .const import REPORT_PARAMETERS
from .const import REQUEST_EVENTS_ON_STARTUP
from .const import SECURITY_LEVEL
from .const import SEND_REG
from .const import VTN_ADDRESS
from .const import VTN_CA_CERT
from .const import VTN_ID
from homeassistant.helpers.typing import ConfigType, HomeAssistantType
from homeassistant.config_entries import ConfigEntry
_LOGGER = logging.getLogger(__name__)


# def setup_platform(hass, config, add_entities, discovery_info=None):
#     dom_data = hass.data.get(DOMAIN)
#     oadr_client = dom_data.get(DATA_CLIENT)
#     if oadr_client:
#         add_entities([VENConnectedSensor(hass, oadr_client,)])

# async def async_setup(hass, config):
#     pass


async def async_setup_entry(hass: HomeAssistantType, entry: ConfigEntry, async_add_devices
                            ) -> bool:
    _LOGGER.info("in the sensor plat form async setup entry")
    dom_data = hass.data.get(DOMAIN)
    oadr_client = dom_data.get(DATA_CLIENT)
    oadr_client.main_process_loop()

    if oadr_client:
        async_add_devices([VENConnectedSensor(hass, oadr_client,)])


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
        _LOGGER.info(f"client: {self._client}")
        self._client.send_oadr_poll()
        active_events = self._client.active_events()

        self._state = self._client.ven_online
        events = {}
        _LOGGER.info(f"Active Events:")
        for event in active_events:
            _LOGGER.info(f"{str(event)}")
            events[event.event_id] = str(event)
        self._attributes = {'active events': events}
