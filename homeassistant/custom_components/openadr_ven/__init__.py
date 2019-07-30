"""Support for OpenADR"""
import logging

import voluptuous as vol
from custom_components import balena

from . import const
from .oadr_agent import OpenADRVenAgent
from homeassistant.config_entries import ConfigEntry
from homeassistant.config_entries import SOURCE_IMPORT
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType
from homeassistant.helpers.typing import HomeAssistantType

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = vol.Schema(
    {
        const.DOMAIN: vol.Schema(
            {
                vol.Required(const.VTN_ID): cv.string,
                vol.Required(const.VTN_ADDRESS): cv.string,
                vol.Required(const.SEND_REG): cv.string,
                vol.Required(const.SECURITY_LEVEL): cv.string,
                vol.Required(const.POLL_INTERVAL_SECS): int,
                vol.Required(const.LOG_XML): cv.string,
                vol.Required(const.OPT_IN_TIMEOUT_SECS): int,
                vol.Required(const.OPT_IN_DEFAULT_DECISION): cv.string,
                vol.Required(const.REQUEST_EVENTS_ON_STARTUP): cv.string,
                vol.Required(const.REPORT_PARAMETERS): cv.string,
                vol.Required(const.CLIENT_CERT): cv.string,
                vol.Required(const.CONF_APP_KEY): cv.string,
                vol.Required(const.VTN_CA_CERT): cv.string,
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)


async def async_setup(hass: HomeAssistantType, config: ConfigEntry) -> bool:
    """ Set up the OpenADR Ven client"""

    hass.data[const.DOMAIN] = {}
    hass.data[const.DOMAIN][const.DATA_CLIENT] = {}

    if const.DOMAIN not in config:
        return True

    # Store config for use during entry setup:
    hass.data[const.DOMAIN][const.DATA_CONFIG] = config

    # Return boolean to indicate that initialization was successful.
    _LOGGER.info("OpenADR VEN setup complete")
    return True


async def async_setup_entry(hass: HomeAssistantType, entry: ConfigEntry) -> bool:
    """Setup a VEN from a config flow entry"""

    config = hass.data[const.DOMAIN][const.DATA_CONFIG]
    _LOGGER.info(f"config info: {config}")
    _LOGGER.info(f"entry info: {entry}")
    ven_config = config.get(const.DOMAIN)
    vtn_address = ven_config.get(const.VTN_ADDRESS)
    ven_id = balena.get_device_uuid()
    ven_name = balena.get_device_name()
    vtn_id = ven_config.get(const.VTN_ID)
    send_registration = ven_config.get(const.SEND_REG)
    security_level = ven_config.get(const.SECURITY_LEVEL)
    poll_interval_secs = ven_config.get(const.POLL_INTERVAL_SECS)
    log_xml = ven_config.get(const.LOG_XML)
    opt_in_timeout_secs = ven_config.get(const.OPT_IN_TIMEOUT_SECS)
    opt_in_default_decision = ven_config.get(const.OPT_IN_DEFAULT_DECISION)
    request_events_on_startup = ven_config.get(const.REQUEST_EVENTS_ON_STARTUP)
    report_parameters = ven_config.get(const.REPORT_PARAMETERS)

    client_cert = entry.data["client_cert"]
    vtn_ca_cert = entry.data["vtn_ca_cert"]

    _LOGGER.info(f"client cert: {entry.data['client_cert']}")
    _LOGGER.info(f"vtn ca cert: {entry.data['vtn_ca_cert']}")

    client = OpenADRVenAgent(
        ven_id,
        ven_name,
        vtn_id,
        vtn_address,
        send_registration,
        security_level,
        poll_interval_secs,
        log_xml,
        opt_in_timeout_secs,
        opt_in_default_decision,
        request_events_on_startup,
        report_parameters,
        client_cert,
        vtn_ca_cert,
    )
    hass.data[const.DOMAIN][const.DATA_CLIENT] = client
    hass.async_add_job(hass.config_entries.async_forward_entry_setup(entry, "sensor"))
    # Return boolean to indicate that initialization was successful.
    _LOGGER.info("OpenADR VEN entry setup complete")
    return True
