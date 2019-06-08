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
VTN_ID = "1"
CERTIFICATE = "custom_components/OpenADR_Ven/certificates/certificate.pem"
PRIVATE_KEY = "custom_components/OpenADR_Ven/certificates/private_key.pem"



if __name__ != "__main__":
   _log = logging.getLogger(__name__) 
else:
    class Logger():
        def info(self, message):
                print ("Info: %s" %message)
        def warning(self, message):
                print ("Warn: %s" %message)
        def error(self, message):
                print ("Error: %s" %message)
    _log = Logger()


def setup(hass, config):
    """
    Start polling the VTN
    """
    _log.info("setting upppppppppppppppppppppppppppppppppppppppppppppppppppppppppppp")
        
    # Return boolean to indicate that initialization was successful.
    return True


        
if __name__ == "__main__":
    setup(hass=None, config=None)
