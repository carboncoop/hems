import logging
from datetime import datetime
from datetime import timedelta

from custom_components import balena

from . import const
from .pyoadr import OpenADRVenAgent
from homeassistant.components.binary_sensor import BinarySensorDevice
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.typing import HomeAssistantType

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(seconds=15)


async def async_setup_entry(
    hass: HomeAssistantType, entry: ConfigEntry, async_add_devices
) -> bool:
    _LOGGER.info("in the sensor plat form async setup entry")
    dom_data = hass.data.get(const.DOMAIN)
    if dom_data.get(const.DATA_CLIENT):
        oadr_client = dom_data.get(const.DATA_CLIENT)
    else:
        config = dom_data.get(const.DATA_CONFIG)
        ven_config = config.get(const.DOMAIN)
        oadr_client = OpenADRVenAgent(
            ven_id=balena.get_device_uuid(),
            vtn_id=ven_config.get(const.VTN_ID),
            vtn_address=ven_config.get(const.VTN_ADDRESS),
            poll_interval_secs=ven_config.get(const.POLL_INTERVAL_SECS),
            log_xml=ven_config.get(const.LOG_XML),
            opt_in_timeout_secs=ven_config.get(const.OPT_IN_TIMEOUT_SECS),
            opt_in_default_decision=ven_config.get(const.OPT_IN_DEFAULT_DECISION),
            report_parameters=ven_config.get(const.REPORT_PARAMETERS),
            client_pem_bundle=ven_config.get(const.CLIENT_PEM_BUNDLE),
            vtn_ca_cert=ven_config.get(const.VTN_CA_CERT_FILEPATH),
        )
    oadr_client.onstart_method()

    if oadr_client:
        async_add_devices([VENConnectedSensor(hass, oadr_client)])


class VENConnectedSensor(BinarySensorDevice):
    def __init__(self, hass, client):
        self._name = "Binary VEN Sensor"
        self._state = False
        self._client = client
        self.last_poll = None
        self._attributes = {}

    @property
    def name(self):
        """Return the name of the sensor."""
        return self._name

    @property
    def is_on(self):
        """Return true if an event is in progress"""

        return self._state

    @property
    def device_state_attributes(self):
        """Return device specific state attributes."""
        return self._attributes

    def update(self):
        self._client.main_process_loop()
        active_events = self._client.active_events()
        events = {}
        _LOGGER.info("Active Events:")
        self._state = self._client.is_event_in_progress()
        for event in active_events:
            _LOGGER.info(str(event))
            events[event.event_id] = event.as_json_compatible_object()
            state_key = f"{const.DOMAIN}.event_{event.event_id}"
            self.hass.states.set(f"{const.DOMAIN}.last_hass_update", datetime.utcnow())
            self.hass.states.set(f"{state_key}_start_time", event.iso_start_time)
            self.hass.states.set(f"{state_key}_end_time", event.iso_end_time)

        self._attributes = {"active events": events}
