import logging

import requests
import voluptuous as vol
from custom_components import balena

from . import const
from .oadr_agent import OpenADRVenAgent
from homeassistant import config_entries

_LOGGER = logging.getLogger(__name__)


@config_entries.HANDLERS.register(const.DOMAIN)
class OAdrFlowHandler(config_entries.ConfigFlow):
    """Handle a config flow."""

    def __init__(self):
        pass

    async def async_step_get_ca(self):
        """Gets the certificate authority cert from a vtn endpoint"""
        _LOGGER.info("starting step get ca")
        config = self.hass.data[const.DOMAIN][const.DATA_CONFIG]
        ven_config = config.get(const.DOMAIN)
        # TODO: remove the cert from this call, it won't be needed soon.
        try:
            ca_response = requests.get(
                url=ven_config.get(const.VTN_CA_CERT_URL),
                cert=ven_config.get(const.CLIENT_PEM_BUNDLE),
            )
            ca_response.raise_for_status()
        except requests.HTTPError as error:
            _LOGGER.info(error.response.text)
            return self.async_abort(reason="problem_getting_CA_cert")

        ca_cert_file = open(ven_config.get(const.VTN_CA_CERT_FILEPATH), "w")
        ca_cert_file.write(ca_response.text)
        ca_cert_file.close()
        _LOGGER.info("finished step get ca")

        return await self.async_create_openadr_client()

    async def async_create_openadr_client(self):
        """Initialises an OpenADRVenAgent and stores it in hass data"""
        _LOGGER.info("starting step create openadr client")

        config = self.hass.data[const.DOMAIN][const.DATA_CONFIG]
        ven_config = config.get(const.DOMAIN)

        client = OpenADRVenAgent(
            ven_id=balena.get_device_uuid(),
            ven_name=balena.get_device_name(),
            vtn_id=ven_config.get(const.VTN_ID),
            vtn_address=ven_config.get(const.VTN_ADDRESS),
            send_registration=False,
            security_level=ven_config.get(const.SECURITY_LEVEL),
            poll_interval_secs=ven_config.get(const.POLL_INTERVAL_SECS),
            log_xml=ven_config.get(const.LOG_XML),
            opt_in_timeout_secs=ven_config.get(const.OPT_IN_TIMEOUT_SECS),
            opt_in_default_decision=ven_config.get(const.OPT_IN_DEFAULT_DECISION),
            request_events_on_startup=ven_config.get(const.REQUEST_EVENTS_ON_STARTUP),
            report_parameters=ven_config.get(const.REPORT_PARAMETERS),
            client_pem_bundle=ven_config.get(const.CLIENT_PEM_BUNDLE),
            vtn_ca_cert=ven_config.get(const.VTN_CA_CERT_FILEPATH),
        )
        self.hass.data[const.DOMAIN][const.DATA_CLIENT] = client
        _LOGGER.info("finished step create openadr client")

        return self.async_create_entry(title="client", data={"client": "yes"})

    async def async_step_user(self, user_input):
        """Handle a flow initialized by the user."""
        if user_input is not None:
            # not doing anything at the moment, as config flow is a wip
            _LOGGER.info("user input being handled %s", user_input)
            return await self.async_step_get_ca()

        return await self._show_pem_input_form()

    async def _show_pem_input_form(self):
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(const.CLIENT_PEM_BUNDLE): str}),
        )
