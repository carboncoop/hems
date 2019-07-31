import logging

import voluptuous as vol

from . import const
from homeassistant import config_entries

_LOGGER = logging.getLogger(__name__)


@config_entries.HANDLERS.register(const.DOMAIN)
class OAdrFlowHandler(config_entries.ConfigFlow):
    """Handle a config flow."""

    def __init__(self):
        pass

    async def async_step_user(self, user_input):
        """Handle a flow initialized by the user."""
        if user_input is not None:
            # not doing anything at the moment, as config flow is a wip
            _LOGGER.info("user input being handled %s", user_input)
            return self.async_create_entry(title="PEM Info", data=user_input)

        return await self._show_pem_input_form()

    async def _show_pem_input_form(self):
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(const.CLIENT_PEM_BUNDLE): str}),
        )
