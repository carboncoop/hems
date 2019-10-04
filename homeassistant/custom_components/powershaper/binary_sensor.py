"""Binary sensor for the PowerShaper service.
   If True, an OpenADR event is in progress
"""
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
    oadr_agent = OpenADRVenAgent(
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

    if oadr_agent:
        async_add_devices([VENConnectedSensor(hass, oadr_agent)])


class VENConnectedSensor(BinarySensorDevice):
    def __init__(self, hass, agent):
        self._name = const.BINARY_SENSOR_NAME
        self._state = False
        self._agent = agent
        self._agent.request_events()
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
        # self._agent.add_telemetry_json(
        #     report_specifier_id="ccoop_telemetry_evse_status",
        #     values={"state": 21, "amp": 240, "wh": 250},
        # )

        self._agent.tick()
        active_or_pending_events = self._agent.active_or_pending_events
        self._state = self._agent.is_event_in_progress
        self._attributes={"events":active_or_pending_events}
        
        _LOGGER.info("Event in progress? %s", self._agent.is_event_in_progress)
        self.hass.states.set(f"{const.DOMAIN}.last_hass_update", datetime.utcnow())
        
        _LOGGER.info("ACTIVE EVENTS:::::")
        for event in self._agent.active_events:
            _LOGGER.info(str(event))
        _LOGGER.info("NEAR EVENTS:::::")
        for event in self._agent.near_events:
            _LOGGER.info(str(event))
        _LOGGER.info("FAR EVENTS:::::")
        for event in self._agent.far_events:
            _LOGGER.info(str(event))
        _LOGGER.info("UNRESPONDED EVENTS:::::")
        for event in self._agent.unresponded_events:
            _LOGGER.info(str(event))
        _LOGGER.info("ACTIVE OR PENDING EVENTS:::::")
        
        
        if active_or_pending_events:
            def event_time_min(event):
                return event.start_time
            next_event=min(active_or_pending_events,key=event_time_min)
            self.hass.states.set(
                f"{const.DOMAIN}.next_event", f"{event.start_time}"
            )

            for event in active_or_pending_events:
                _LOGGER.info(str(event))
                self.hass.states.set(
                    f"{const.DOMAIN}.{event.event_id}_starts", event.start_time
                )
                self.hass.states.set(
                    f"{const.DOMAIN}.{event.event_id}_ends", event.end_time
                )
    
