#from volttron.services.core.OpenADRVenAgent.openadrven.agent import *


DOMAIN = 'OpenADR_VEN'

def setup(hass, config):
   # logger.info("hola")
    hass.states.set('openADRVen.hello_world', 'we are here')
        
        
    # Return boolean to indicate that initialization was successful.
    return True

