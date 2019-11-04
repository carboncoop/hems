import logging
import ipaddress

import requests
import voluptuous as vol

from homeassistant.helpers import config_validation as cv

from . import const

_LOGGER = logging.getLogger(__name__)

SERVICE_REPORT_SPECIFIER_ID = "report_specifier_id"
SERVICE_VALUES = "values"
SERVICE_IP="ip"

def validate_ip(value):
    """Validate ip."""
    try:
        ipaddress.ip_address(value)
        return value
    except ValueError:
        raise vol.Invalid("Invalid IP address passed in: {}".format(value))

SERVICE_TELEMETRY_SCHEMA = vol.All(
    vol.Schema(
        {
            vol.Required(SERVICE_REPORT_SPECIFIER_ID): str,
            vol.Required(SERVICE_VALUES): dict,
        }
    ),
)

SERVICE_GET_TELEMETRY_SCHEMA = vol.All(
    vol.Schema(
        {
            vol.Required(SERVICE_REPORT_SPECIFIER_ID): str,
            vol.Required(SERVICE_IP): validate_ip,
        }
    ),
)

async def async_setup_services(hass):
    """Set up services for PowerShaper integration."""
    if hass.data.get(const.POWERSHAPER_SERVICES, False):
        return

    hass.data[const.POWERSHAPER_SERVICES] = True

    async def async_call_powershaper_service(service_call):
        """Service routing."""
        service = service_call.service
        service_data = service_call.data

        if service == const.SERVICE_TELEMETRY:
            await async_service_add_openadr_telemetry(hass, service_data)

        if service == const.SERVICE_GET_TELEMETRY:
            await async_service_get_openadr_telemetry_json_from_endpoint(hass, service_data)

        # Add any other service definition here

    hass.services.async_register(
        const.DOMAIN,
        const.SERVICE_TELEMETRY,
        async_call_powershaper_service,
        schema=SERVICE_TELEMETRY_SCHEMA,
    )
    
    hass.services.async_register(
        const.DOMAIN,
        const.SERVICE_GET_TELEMETRY,
        async_call_powershaper_service,
        schema=SERVICE_GET_TELEMETRY_SCHEMA,
    )

async def async_unload_services(hass):
    """Unload PowerShaper services."""
    if not hass.data.get(const.POWERSHAPER_SERVICES):
        return

    hass.data[const.POWERSHAPER_SERVICES] = False

    hass.services.async_remove(const.DOMAIN,const.SERVICE_TELEMETRY)

# Service definitions
async def async_service_add_openadr_telemetry(hass,data):
    oadr_agent=hass.data[const.DOMAIN][const.OADR_AGENT]
    oadr_agent.add_telemetry_json(data['report_specifier_id'],data['values'])
    
async def async_service_get_openadr_telemetry_json_from_endpoint(hass,data):
    ip=data['ip']
    values=requests.get('http://{}/status'.format(ip)).json()
    oadr_agent=hass.data[const.DOMAIN][const.OADR_AGENT]
    oadr_agent.add_telemetry_json(data['report_specifier_id'],values)
    
