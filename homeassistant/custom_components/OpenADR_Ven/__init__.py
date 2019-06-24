import os
import sys
if __name__ == "custom_components.OpenADR_Ven":  # if running from a HA
    sys.path = [os.path.dirname(os.path.realpath(__file__))] + sys.path # otherwise agent's absolute imports break
import logging
import requests
import sched
import time
from pprint import pprint
import pdb
from agent import OpenADRVenAgent



DOMAIN = 'OpenADR_VEN'

MOCK_VTN = False
POLL_FREQUENCY = 30

if MOCK_VTN:
    VTN_URL = "http://127.0.0.1:8080/"
    ENDPOINT_BASE = "/cgi-bin/"
else:
    VTN_URL = "http://localhost:8001"
    ENDPOINT_BASE = 'OpenADR2/Simple/2.0b/'

logging.basicConfig(level=logging.DEBUG)
_LOGGER = logging.getLogger(__name__)



        
VEN_ID = 0
VTN_ID = "1"
CERTIFICATE = "custom_components/OpenADR_Ven/certificates/certificate.pem"
PRIVATE_KEY = "custom_components/OpenADR_Ven/certificates/private_key.pem"


def setup(hass, config):
    """
    Start polling the VTN
    """
    _LOGGER.debug("setting up")
    ven_agent = OpenADRVenAgent(
        ven_id= "0",
        ven_name= "ven01",
        vtn_id= "ccoopvtn01",
        vtn_address= VTN_URL,
        db_path= "./openadr.sqlite",
        send_registration= "False",
        security_level= "standard",
        poll_interval_secs= 15,
        log_xml= "True",
        opt_in_timeout_secs= 3,
        opt_in_default_decision= "optIn",
        request_events_on_startup= "False",
        report_parameters= None
        )
    ven_agent.send_oadr_poll()  
    
    
        
    # Return boolean to indicate that initialization was successful.
    return True


        
if __name__ == "__main__":
    setup(hass=None, config=None)
