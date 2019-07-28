import logging

import voluptuous as vol
from custom_components import balena

from .const import CLIENT_CERT
from .const import CONF_APP_KEY
from .const import DATA_CLIENT
from .const import DOMAIN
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
from .oadr_agent import OpenADRVenAgent
from homeassistant.helpers import config_validation as cv

DATA_CONFIG = 'config'
_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = vol.Schema({
    DOMAIN:
        vol.Schema({
            vol.Required(VTN_ID): cv.string,
            vol.Required(VTN_ADDRESS): cv.string,
            vol.Required(SEND_REG): cv.string,
            vol.Required(SECURITY_LEVEL): cv.string,
            vol.Required(POLL_INTERVAL_SECS): int,
            vol.Required(LOG_XML): cv.string,
            vol.Required(OPT_IN_TIMEOUT_SECS): int,
            vol.Required(OPT_IN_DEFAULT_DECISION): cv.string,
            vol.Required(REQUEST_EVENTS_ON_STARTUP): cv.string,
            vol.Required(REPORT_PARAMETERS): cv.string,
            vol.Required(CLIENT_CERT): cv.string,
            vol.Required(CONF_APP_KEY): cv.string,
            vol.Required(VTN_CA_CERT): cv.string,
        })
}, extra=vol.ALLOW_EXTRA)


async def async_setup(hass, config):
    """
    Load configuration
    """

    hass.data[DOMAIN] = {}
    hass.data[DOMAIN][DATA_CLIENT] = {}

    if DOMAIN not in config:
        return True

    # Store config for use during entry setup:
    hass.data[DOMAIN][DATA_CONFIG] = config

    ven_config = config.get(DOMAIN)
    vtn_address = ven_config.get(VTN_ADDRESS)
    ven_id = balena.get_device_uuid()
    ven_name = balena.get_device_name()
    vtn_id = ven_config.get(VTN_ID)
    send_registration = ven_config.get(SEND_REG)
    security_level = ven_config.get(SECURITY_LEVEL)
    poll_interval_secs = ven_config.get(POLL_INTERVAL_SECS)
    log_xml = ven_config.get(LOG_XML)
    opt_in_timeout_secs = ven_config.get(OPT_IN_TIMEOUT_SECS)
    opt_in_default_decision = ven_config.get(OPT_IN_DEFAULT_DECISION)
    request_events_on_startup = ven_config.get(REQUEST_EVENTS_ON_STARTUP)
    report_parameters = ven_config.get(REPORT_PARAMETERS)
    client_cert = ven_config.get(CLIENT_CERT)
    vtn_ca_cert = ven_config.get(VTN_CA_CERT)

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
        vtn_ca_cert
    )
    hass.data[DOMAIN][DATA_CLIENT] = client

    client.send_oadr_poll()

    # hass.states.set('openadr_ven', 'Works')
    # Return boolean to indicate that initialization was successful.
    _LOGGER.info("OpenADR VEN setup complete")
    return True
