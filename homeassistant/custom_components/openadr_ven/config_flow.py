import logging
import voluptuous as vol

from homeassistant import config_entries

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


@config_entries.HANDLERS.register(DOMAIN)
class FlowHandler(config_entries.ConfigFlow):
    """Handle a config flow."""

    def __init__(self):
        pass

    async def async_step_user(self, user_input):
        """Handle a flow initialized by the user."""

        if user_input is not None:
            return self.async_create_entry(
                title="PEM Info",
                data=user_input
            )

        return await self._show_pem_input_form()

    async def _show_pem_input_form(self):
        return self.async_show_form(step_id='user', data_schema=vol.Schema({
            vol.Required('vtn_ca_cert'): str,
            vol.Required('client_cert'): str
        }))
