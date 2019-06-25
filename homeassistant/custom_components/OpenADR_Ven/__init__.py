import os
import sys
#if __name__ == "custom_components.OpenADR_Ven":  # if running from a HA
#    sys.path = [os.path.dirname(os.path.realpath(__file__))] + sys.path # otherwise agent's absolute imports break
import logging
import requests
import sched
import time
from pprint import pprint
import pdb
from .volttron_VenAgent.agent import OpenADRVenAgent

DOMAIN = 'OpenADR_VEN'

MOCK_VTN = True

logging.basicConfig(level=logging.DEBUG)
_LOGGER = logging.getLogger(__name__)


def setup(hass, config):
    """
    Load configuration
    Create the VEN client
    Send a Poll to VTN
    """  
    ven_config = config.get('OpenADR_Ven')
    if MOCK_VTN:
        vtn_address = "http://127.0.0.1:8080/cgi-bin"
    else:
        vtn_address = ven_config.get('vtn_address')
    db_path = "./openadr.sqlite"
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

    _LOGGER.debug("setting up")
    ven_agent = OpenADRVenAgent(db_path, ven_id, ven_name, vtn_id, vtn_address, send_registration, security_level,
                                poll_interval_secs, log_xml, opt_in_timeout_secs, opt_in_default_decision,
                                request_events_on_startup, report_parameters)

    ven_agent.send_oadr_poll()  
        
    # Return boolean to indicate that initialization was successful.
    return True


        

if __name__ == "__main__":
    config = {
        'OpenADR_Ven':{
            'ven_id':"0",
            'ven_name':"ven01",
            'vtn_id': "vtn01",
            'vtn_address': "https://vtn.org",
            'send_registration':"False",
            'security_level':"standard",
            'poll_interval_secs':15,
            'log_xml':"True",
            'opt_in_timeout_secs':3,
            'opt_in_default_decision':"optIn",
            'request_events_on_startup':"False",
            'report_parameters':None
        }
    }
    setup(hass=None, config=config)
