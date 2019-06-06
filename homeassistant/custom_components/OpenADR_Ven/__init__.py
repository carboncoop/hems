import logging
import requests
import sched
import time
from io import StringIO
from pprint import pprint
import pdb

if __name__ != "__main__":
    from .oadr_20b import *
    from .oadr_20b import parseString
else:
    from oadr_20b import *
    from oadr_20b import parseString
 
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

VTN_REQUESTS = {
    'oadrResponse',
    'oadrDistributeEvent',
    'oadrCreateReport',
    'oadrRegisterReport',
    'oadrCancelReport',
    'oadrUpdateReport',
    'oadrCancelPartyRegistration',
    'oadrRequestReregistration'
}

OPENADR_ERROR_CODES = {
    #Compliance Error Codes
    "450": "Out of sequence (event ordering, uid ordering, modification number sequencing)",
    "451": "Not Allowed (changing an event in the past)",
    "452": "Invalid ID (eventID, optID, requestID, registrationID, etc.)",
    "453": "Not recognized (reportName, signalName, etc.)",
    "454": "Invalid Data (out of range signal or report data)",
    "455": "Open", "456": "Open", "457": "Open", "458": "Open",
    "459": "Compliance Error - Other",
    #Deployment Errors
    "460": "Signal not supported (recognized, but not supported)",
    "461": "Report not supported (recognized, but not supported)",
    "462": "Target mismatch (cannot resolve target/market context to VEN or its resources)",
    "463": "Not Registered/Authorized",
    "464": "Open", "465": "Open", "466": "Open", "467": "Open", "468": "Open",
    "469": "Deployment Error - Other"
}

_LOGGER = logging.getLogger(__name__)

def setup(hass, config):
    """
    Start polling the VTN
    """
    ven = OpenADR_VEN()
    ven.send_oadrPoll(hass)
        
    # Return boolean to indicate that initialization was successful.
    return True

class OpenADR_VEN():    
    
    def send_oadrPoll(self, hass):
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
            if __name__ != "__main__":
                certificates = (hass.config.path() + "/" + CERTIFICATE, hass.config.path() + "/" + PRIVATE_KEY)        
            else:
                certificates = ()
            r = requests.post(url, data=oard_payload_xml, headers=headers, cert=certificates)
            
            if r.status_code != 200:
                raise Exception("HTTP error - " . r.status_code)
            else:
                oadr_payload_object = parseString(r.content, silence=True) # silence=True -> returns an object
                if not isinstance(oadr_payload_object, oadrPayload):
                    raise Exception("VTN Response is not oadrPayload - %s" %(type(oadr_payload_object)))
                else:
                    for key in oadr_payload_object.oadrSignedObject.__dict__:
                        if  key in VTN_REQUESTS and getattr(oadr_payload_object.oadrSignedObject, key) != None:
                            handler_function = "handle_" + key
                            if hasattr(self, handler_function):
                                _LOGGER.info("VTN response " + key)
                                pprint("VTN response " + key)
                                getattr(self, handler_function)()    # call handler method for this specific VTN response                            
                            elif key in VTN_REQUESTS:
                                _LOGGER.error("460 - " + OPENADR_ERROR_CODES.get("460")); # Signal not supported (recognized, but not supported)
                            
        except Exception as err:
            _LOGGER.error(err)
    
    def send_oadrPoll_loop(self, hass):
        self.send_oadrPoll(hass)
        s = sched.scheduler(time.time, time.sleep)
        s.enter(POLL_FREQUENCY, 1, self.send_oadrPoll_loop)
        s.run()
        
    def handle_oadr_response(self):
        _LOGGER.info('Handling oadrResponse')
        print('Handling oadrResponse')
        

if __name__ == "__main__":
    setup(hass=None, config=None)
