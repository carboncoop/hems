import logging

import requests
import voluptuous as vol
from custom_components import balena

from . import const
from homeassistant import config_entries

_LOGGER = logging.getLogger(__name__)


@config_entries.HANDLERS.register(const.DOMAIN)
class OAdrFlowHandler(config_entries.ConfigFlow):
    """Configuration flow for the openadr ven component"""

    async def async_step_get_ca(self):
        """Gets the certificate authority cert from a vtn endpoint"""
        config = self.hass.data[const.DOMAIN][const.DATA_CONFIG]
        ven_config = config.get(const.DOMAIN)
        ca_response = requests.get(url=ven_config.get(const.CA_CERT_URL))
        ca_response.raise_for_status()

        try:
            ca_cert_file = open(ven_config.get(const.CA_CERT_FILEPATH), "w")
            ca_cert_file.write(ca_response.text)
            ca_cert_file.close()
        except IOError as error:
            _LOGGER.info("file error: %s", error)
            raise IOError

        return await self.async_create_openadr_client()

    async def async_create_openadr_client(self):
        """Initialises an OpenADRVenAgent and stores it in hass data"""
        from pyoadr_ven import OpenADRVenAgent

        config = self.hass.data[const.DOMAIN][const.DATA_CONFIG]
        ven_config = config.get(const.DOMAIN)

        client = OpenADRVenAgent(
            ven_id=balena.get_device_uuid(),
            vtn_id=ven_config.get(const.VTN_ID),
            vtn_address=ven_config.get(const.VTN_ADDRESS),
            security_level=ven_config.get(const.SECURITY_LEVEL),
            poll_interval_secs=ven_config.get(const.POLL_INTERVAL_SECS),
            log_xml=ven_config.get(const.LOG_XML),
            opt_in_timeout_secs=ven_config.get(const.OPT_IN_TIMEOUT_SECS),
            opt_in_default_decision=ven_config.get(const.OPT_IN_DEFAULT_DECISION),
            report_parameters=ven_config.get(const.REPORT_PARAMETERS),
            client_pem_bundle=ven_config.get(const.CLIENT_PEM_BUNDLE_FILEPATH),
            vtn_ca_cert=ven_config.get(const.CA_CERT_FILEPATH),
        )
        self.hass.data[const.DOMAIN][const.DATA_CLIENT] = client

        return self.async_create_entry(title="client", data={"client": "yes"})

    async def async_step_user(self, user_input):
        """Handle a flow initialized by the user."""
        if user_input is not None:

            try:
                await self._call_hub_for_certificate(
                    balena.get_device_uuid, user_input[const.INSTALLATION_SHORTCODE]
                )
            except IOError:
                return self.async_abort(reason="problem_saving_client_pem")
            except requests.HTTPError:
                return self.async_abort(reason="problem_getting_client_pem")

            try:
                return await self.async_step_get_ca()
            except IOError:
                return self.async_abort(reason="problem_saving_CA_cert")
            except requests.HTTPError:
                return self.async_abort(reason="problem_getting_CA_cert")

        return await self._show_pem_input_form()

    async def _show_pem_input_form(self):
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(const.INSTALLATION_SHORTCODE): str}),
        )

    async def _call_hub_for_certificate(self, device_id: str, shortcode: str):
        """ use the shortcode to authenticate against a hub url.
            send the balena device uuid and shortcode
            get back a pem bundle and store it as a file in const.CLIENT_PEM_BUNDLE_FILEPATH
        """
        _LOGGER.info("installation shortcode is %s", shortcode)
        config = self.hass.data[const.DOMAIN][const.DATA_CONFIG]
        ven_config = config.get(const.DOMAIN)
        payload = {"hems_id": balena.get_device_uuid(), "code": shortcode}
        hub_response = requests.post(
            url=ven_config.get(const.HUB_HEMS_REGISTRATION_URL), data=payload
        )
        _LOGGER.info("request made: %s", hub_response.status_code)
        hub_response.raise_for_status()

        try:
            pem_file = open(ven_config.get(const.CLIENT_PEM_BUNDLE_FILEPATH), "w")
            pem_file.write(hub_response.json()["pem_bundle"])

            pem_file.close()
        except IOError as error:
            _LOGGER.info("file error: %s", error)
            raise IOError
        return
