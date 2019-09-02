import logging
from datetime import datetime
from datetime import timedelta

from custom_components import balena

from . import const
from homeassistant.components.binary_sensor import BinarySensorDevice
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.typing import HomeAssistantType

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(seconds=15)


async def async_setup_entry(
    hass: HomeAssistantType, entry: ConfigEntry, async_add_devices
) -> bool:
    from pyoadr_ven import OpenADRVenAgent

    dom_data = hass.data.get(const.DOMAIN)
    config = dom_data.get(const.DATA_CONFIG)
    ven_config = config.get(const.DOMAIN)
    oadr_client = OpenADRVenAgent(
        ven_id=balena.get_device_uuid(),
        vtn_id=ven_config.get(const.VTN_ID),
        vtn_address=ven_config.get(const.VTN_ADDRESS),
        poll_interval_secs=ven_config.get(const.POLL_INTERVAL_SECS),
        log_xml=ven_config.get(const.LOG_XML),
        opt_timeout_secs=ven_config.get(const.OPT_TIMEOUT_SECS),
        opt_default_decision=ven_config.get(const.OPT_DEFAULT_DECISION),
        report_parameters=ven_config.get(const.REPORT_PARAMETERS),
        client_pem_bundle=ven_config.get(const.CLIENT_PEM_BUNDLE_FILEPATH),
        vtn_ca_cert=ven_config.get(const.CA_CERT_FILEPATH),
        db_filepath=ven_config.get(const.DB_FILEPATH),
    )
    oadr_client.onstart_method()

    if oadr_client:
        async_add_devices([VENConnectedSensor(hass, oadr_client)])


class VENConnectedSensor(BinarySensorDevice):
    def __init__(self, hass, client):
        self._name = const.BINARY_SENSOR_NAME
        self._state = False
        self._client = client
        self._client.onstart_method()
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
        self._client.run_main_processes()
        active_or_pending_events = self._client.active_or_pending_events
        self._state = self._client.is_event_in_progress
        _LOGGER.info("Event in progress? %s", self._client.is_event_in_progress)
        self.hass.states.set(f"{const.DOMAIN}.last_hass_update", datetime.utcnow())

        _LOGGER.info("ACTIVE EVENTS:::::")
        for event in self._client.active_events:
            _LOGGER.info(str(event))
        _LOGGER.info("NEAR EVENTS:::::")
        for event in self._client.near_events:
            _LOGGER.info(str(event))
        _LOGGER.info("FAR EVENTS:::::")
        for event in self._client.far_events:
            _LOGGER.info(str(event))
        _LOGGER.info("UNRESPONDED EVENTS:::::")
        for event in self._client.unresponded_events:
            _LOGGER.info(str(event))
        _LOGGER.info("ACTIVE OR PENDING EVENTS:::::")
        for event in active_or_pending_events:
            _LOGGER.info(str(event))
            self.hass.states.set(
                f"{const.DOMAIN}.{event.event_id}_starts", event.start_time
            )
            self.hass.states.set(
                f"{const.DOMAIN}.{event.event_id}_ends", event.end_time
            )
