import logging
from .oadr_agent import OpenADRVenAgent

DOMAIN = 'openadr_ven'

logging.basicConfig(level=logging.DEBUG)
_LOGGER = logging.getLogger(__name__)


def setup(hass, config):
    """
    Load configuration
    """
    ven_config = config.get('openadr_ven')
    vtn_address = ven_config.get('vtn_address')
    ven_id = ven_config.get('ven_id')
    ven_name = ven_config.get('ven_name')
    vtn_id = ven_config.get('vtn_id')
    send_registration = ven_config.get('send_registration')
    security_level = ven_config.get('security_level')
    poll_interval_secs = ven_config.get('poll_interval_secs')
    log_xml = ven_config.get('log_xml')
    opt_in_timeout_secs = ven_config.get('opt_in_timeout_secs')
    opt_in_default_decision = ven_config.get('opt_in_default_decision')
    request_events_on_startup = ven_config.get('request_events_on_startup')
    report_parameters = ven_config.get('report_parameters')
    client_cert=ven_config.get('client_cert')


    agent=OpenADRVenAgent(
        '/config/.homeassistant/home-assistant_v2.db',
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
        client_cert
    )
    agent.main_process_loop()
    # # Return boolean to indicate that initialization was successful.
    return True


if __name__ == "__main__":
    pass
