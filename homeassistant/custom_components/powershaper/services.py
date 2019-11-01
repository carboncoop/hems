POWERSHAPER_SERVICES = "powershaper_services"
SERVICE_TELEMETRY = "add_openadr_telemetry"

async def async_setup_services(hass):
    """Set up services for PowerShaper integration."""
    if hass.data.get(POWERSHAPER_SERVICES, False):
        return

    hass.data[POWERSHAPER_SERVICES] = True

    async def async_call_powershaper_service(service_call):
        """Service routing."""
        service = service_call.service
        service_data = service_call.data

        if service == SERVICE_TELEMETRY:
            await async_service_add_openadr_telemetry(hass, service_data)

        # Add any other service definition here

    hass.services.async_register(
        DOMAIN,
        SERVICE_TELEMETRY,
        async_call_powershaper_service,
    )

async def async_unload_services(hass):
    """Unload PowerShaper services."""
    if not hass.data.get(POWERSHAPER_SERVICES):
        return

    hass.data[POWERSHAPER_SERVICES] = False

    hass.services.async_remove(DOMAIN,SERVICE_TELEMETRY)

# Service definitions
async def async_service_add_openadr_telemetry(hass,data):
    oadr_agent=hass.data[const.DOMAIN][const.OADR_AGENT]
    oadr_agent.add_telemetry_json(data)
    
    
