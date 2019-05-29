from .oadr_20b import *
import logging
import requests
import sched
import time
from io import StringIO
 

DOMAIN = 'OpenADR_VEN'

POLL_FREQUENCY = 30
VTN_URL = "127.0.0.1"
ENDPOINT_BASE = '/OpenADR2/Simple/2.0b/'
VEN_ID = 1
CERTIFICATE= "custom_components/OpenADR_Ven/certificates/certificate.pem"
PRIVATE_KEY = "custom_components/OpenADR_Ven/certificates/private_key.pem"

_LOGGER = logging.getLogger(__name__)

def setup(hass, config):
    """
    Start polling the VTN
    """
    ven = OpenADR_VEN()
    ven.send_poll(hass)
        
    # Return boolean to indicate that initialization was successful.
    return True

class OpenADR_VEN():    
    
    def send_poll(self, hass):
        """Send oadrPoll to the VTN."""
        
        _LOGGER.info("VEN: oadrPoll")
        
        buff = StringIO()
        oadrPollType(schemaVersion="2.0b", venID=VEN_ID).export(outfile=buff, level=1) # level is used for indent the output
        payload_xml = buff.getvalue()
        _LOGGER.info("Payload:\n" + payload_xml)
        url = 'https://' + VTN_URL + ENDPOINT_BASE + "OadrPoll"
        headers = {
            'Content-Length': str(len(payload_xml)),
            'Content-Type': 'application/xml',
            'Host': url
        }
        certificates = (hass.config.path() + "/" + CERTIFICATE, hass.config.path() + "/" + PRIVATE_KEY)
        r = requests.post(url, data=payload_xml, headers=headers, cert=certificates)
        _LOGGER.info(r.json())
        # Check response status code - OpenADR 2.0B section 9.1.5 p. 52
        #r.status_code
        #r.headers
    
    def send_poll_loop(self, hass):
        self.send_poll(hass)
        s = sched.scheduler(time.time, time.sleep)
        s.enter(POLL_FREQUENCY, 1, self.send_poll_loop)
        s.run()

        