import logging
from pprint import pprint
import pdb
from volttron_VenAgent.agent import OpenADRVenAgent

DOMAIN = 'OpenADR_VEN'

logging.basicConfig(level=logging.DEBUG)
_LOGGER = logging.getLogger(__name__)

if __name__ == "__main__":
    config = {
            'ven_id':"0",
            'ven_name':"ven01",
            'vtn_id': "vtn01",
            'vtn_address': "http://127.0.0.1:8080/cgi-bin",
            'db_path': "./openadr.sqlite",
            'send_registration':"False",
            'security_level':"standard",
            'poll_interval_secs':15,
            'log_xml':"True",
            'opt_in_timeout_secs':3,
            'opt_in_default_decision':"optIn",
            'request_events_on_startup':"False",
            'report_parameters':None
    } 
    
    vtn_address = config.get('vtn_address')
    db_path = "./openadr.sqlite"
    ven_id = config.get('ven_id')
    ven_name = config.get('ven_name')
    vtn_id = config.get('vtn_id')
    send_registration = config.get('send_registration')
    security_level = config.get('security_level')
    poll_interval_secs = config.get('poll_interval_secs')
    log_xml = config.get('log_xml')
    opt_in_timeout_secs = config.get('opt_in_timeout_secs')
    opt_in_default_decision = config.get('opt_in_default_decision')
    request_events_on_startup = config.get('request_events_on_startup')
    report_parameters = config.get('report_parameters')
    
    ven_agent = OpenADRVenAgent(db_path, ven_id, ven_name, vtn_id, vtn_address, send_registration, security_level,
                                poll_interval_secs, log_xml, opt_in_timeout_secs, opt_in_default_decision,
                                request_events_on_startup, report_parameters)

    ven_agent.send_oadr_poll()  
