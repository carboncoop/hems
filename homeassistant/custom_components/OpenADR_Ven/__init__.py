import oadr_20b
import requests
import sched
import time
import logging 

DOMAIN = 'OpenADR_VEN'

POLL_FREQUENCY = 30
VTN_URL = "vtn.carbon.coop"
ENDPOINT_BASE = '/OpenADR2/Simple/2.0b/'
VEN_ID = 1
CERTIFICATE = "./certificates/certificate.pem"
PRIVATE_KEY = "./certificates/private_key.pem"

_LOGGER = logging.getLogger(__name__)

def setup(hass, config):
    """
    Start polling the VTN
    """
    agent = OpenADR_VEN()
    agent.send_poll()
        
    # Return boolean to indicate that initialization was successful.
    return True

class OpenADR_VEN():    
    
    def send_poll(self):
        """
        Send oadrPoll to the VTN.
        """
        payload = oadr_20b.oadrPollType("2.0b", VEN_ID).build()
        url = 'https://' + VTN_URL + ENDPOINT_BASE + "OadrPoll"
        headers = {
            'Content-Length': str(len(payload)),
            'Content-Type': 'application/xml',
            'Host': url
        }
        certificates = (CERTIFICATE, PRIVATE_KEY)
        r = requests.post(url, data=payload, headers=headers, cert = certificates)
        _LOGGER.info(r.json())
        # Check response status code - OpenADR 2.0B section 9.1.5 p. 52
        #r.status_code
        #r.headers
    
    def send_poll_loop(self):
        self.send_poll()
        s = sched.scheduler(time.time, time.sleep)
        s.enter(POLL_FREQUENCY, 1, self.send_poll_loop)
        s.run()

        