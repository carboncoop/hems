from .oadr_20b import *
import logging
import requests
import sched
import time
from io import StringIO
from pprint import pprint
import pdb
 
 
DOMAIN = 'OpenADR_VEN'

MOCK_VTN = True
POLL_FREQUENCY = 30

if MOCK_VTN:
    VTN_URL = "http://127.0.0.1:8080/"
    ENDPOINT_BASE = "/cgi-bin/"
else:
    VTN_URL = "https://127.0.0.1/"
    ENDPOINT_BASE = 'OpenADR2/Simple/2.0b/'
        
VEN_ID = 1
CERTIFICATE = "custom_components/OpenADR_Ven/certificates/certificate.pem"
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
        try:
            buff = StringIO()
            oadr_poll_object = oadrPollType(schemaVersion="2.0b", venID=VEN_ID)
            oadr_signed_object = oadrSignedObject(oadrPoll= oadr_poll_object)
            oard_payload_object = oadrPayload(Signature=None, oadrSignedObject=oadr_signed_object)
            oard_payload_object.export(outfile=buff, level=0, pretty_print=True)
            oard_payload_xml = buff.getvalue()            
            _LOGGER.info("Payload:\n" + oard_payload_xml)
            
            url = VTN_URL + ENDPOINT_BASE + "OadrPoll"
            headers = {
                "Content-Length": str(len(oard_payload_xml)),
                "Content-Type": "application/xml",
                "Host": url
            }
            certificates = (hass.config.path() + "/" + CERTIFICATE, hass.config.path() + "/" + PRIVATE_KEY)        
            r = requests.post(url, data=oard_payload_xml, headers=headers, cert=certificates)
            
            #if r.status_code == 200:
              #  PARSE r.content, I don't know how really
            #pdb.set_trace()
            #pprint(r.__dict__)
            # Check response status code - OpenADR 2.0B section 9.1.5 p. 52
            #r.status_code
            #r.headers
        
        except Exception as err:
            _LOGGER.error(err)
    
    def send_poll_loop(self, hass):
        self.send_poll(hass)
        s = sched.scheduler(time.time, time.sleep)
        s.enter(POLL_FREQUENCY, 1, self.send_poll_loop)
        s.run()


