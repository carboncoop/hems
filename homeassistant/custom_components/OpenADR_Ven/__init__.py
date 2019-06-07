import logging
import requests
import sched
import time
from io import StringIO
from pprint import pprint
import pdb
from oadr_common import *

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
    
EIEVENT = ENDPOINT_BASE + 'EiEvent'
POLL = ENDPOINT_BASE + 'OadrPoll'
        
VEN_ID = 1
VTN_ID = "1"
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
    ven = OpenADR_VEN(VEN_ID, VTN_ID)
    ven.send_oadrPoll(hass)
        
    # Return boolean to indicate that initialization was successful.
    return True

class OpenADR_VEN(): 
    
    def __init__(self, ven_id, vtn_id):
        # State variables for VTN request/response processing
        self.oadr_current_service = None
        self.oadr_current_request_id = None
        self.vtn_id = vtn_id
    
    def send_oadrPoll(self, hass):
        """Send oadrPoll to the VTN."""
        
        try:
            self.oadr_current_service = POLL
            oadr_poll_object = oadrPollType(schemaVersion="2.0b", venID=VEN_ID)
            oadr_payload_xml = self.generate_oadr_payload_xml("oadrPoll", oadr_poll_object)
            r = self.send_vtn_request(oadr_payload_xml)            
            
            if r.status_code != 200:
                raise Exception("HTTP error - " . r.status_code)
            else:
                self.process_vtn_response(r.content)
                
        except Exception as err:
            _log.error(err)
    
    def send_oadrPoll_loop(self, hass):
        self.send_oadrPoll(hass)
        s = sched.scheduler(time.time, time.sleep)
        s.enter(POLL_FREQUENCY, 1, self.send_oadrPoll_loop)
        s.run()
        
    def generate_oadr_payload_xml(self, name, object):
        buff = StringIO()
        oadr_signed_object = oadrSignedObject(name=object)
        oadr_payload_object = oadrPayload(Signature=None, oadrSignedObject=oadr_signed_object)
        oadr_payload_object.export(outfile=buff, level=0, pretty_print=True)
        return buff.getvalue()     
    
    def send_vtn_request(self, oadr_payload_xml):
        _log.info("Request to VTN, service: " + self.oadr_current_service)
        _log.info("Payload:\n" + oadr_payload_xml)
        url = VTN_URL + (self.oadr_current_service or POLL)
        headers = {
            "Content-Length": str(len(oadr_payload_xml)),
            "Content-Type": "application/xml",
            "Host": url
        }
        if __name__ != "__main__":
            certificates = (hass.config.path() + "/" + CERTIFICATE, hass.config.path() + "/" + PRIVATE_KEY)        
        else:
            certificates = ()
        return requests.post(url, data=oadr_payload_xml, headers=headers, cert=certificates)
    
    def process_vtn_response(self, xml):
        oadr_payload_object = parseString(xml, silence=True) # silence=True -> returns an object
        if not isinstance(oadr_payload_object, oadrPayload):
            raise Exception("VTN Response is not oadrPayload - %s" %(type(oadr_payload_object)))
        else:
            for key in oadr_payload_object.oadrSignedObject.__dict__:
                if  key in VTN_REQUESTS and getattr(oadr_payload_object.oadrSignedObject, key) != None:
                    handler_function = "handle_" + key
                    if hasattr(self, handler_function):
                        _log.info("VTN response: " + key)
                        getattr(self, handler_function)(getattr(oadr_payload_object.oadrSignedObject, key))    # call handler method for this specific VTN response                            
                    elif key in VTN_REQUESTS:
                        _log.error("460 - " + OPENADR_ERROR_CODES.get("460") + " - " + key); # Signal not supported (recognized, but not supported)
        
    def handle_oadrResponse(self, *arg):
        pass
    
    def handle_oadrDistributeEvent(self, oadr_distribute_event):
        """
            The VTN has responded to an oadrPoll by sending an oadrDistributeEvent.
            Create or update an event, then respond with oadrCreatedEvent.
            For sample XML, see test/xml/sample_oadrDistributeEvent.xml.

           @param oadr_distribute_event: (OadrDistributeEventType) The VTN's request.
        """
        self.oadr_current_service = EIEVENT
        self.oadr_current_request_id = None
        if oadr_distribute_event.get_eiResponse():
            self.check_eiResponse(oadr_distribute_event.eiResponse)

        # OADR rule 41: requestID does not need to be unique.
        self.oadr_current_request_id = oadr_distribute_event.requestID

        vtn_id = oadr_distribute_event.vtnID
        if vtn_id is not None and vtn_id != self.vtn_id:
            raise OpenADRInterfaceException('vtnID failed to match agent config: {}'.format(vtn_id), OADR_BAD_DATA)

        oadr_event_list = oadr_distribute_event.oadrEvent
        if len(oadr_event_list) == 0:
            raise OpenADRInternalException('oadrDistributeEvent received with no events', OADR_EMPTY_DISTRIBUTE_EVENT)

        oadr_event_ids = []
        for oadr_event in oadr_event_list:
            try:
                event = self.handle_oadrEvent(oadr_event)
                if event:
                    oadr_event_ids.append(event.event_id)
            except OpenADRInterfaceException as err:
                # OADR rule 19: If a VTN message contains a mix of valid and invalid events,
                # respond to the valid ones. Don't reject the entire message due to invalid events.
                # OADR rule 48: Log the validation failure and send the error code in oadrCreatedEvent.eventResponse.
                # (The oadrCreatedEvent's eiResponse should contain a 200 -- normal -- status code.)
                _log.warning('Event error: {}'.format(err))
                # Construct a temporary EIEvent to hold data that will be reported in the error return.
                if oadr_event.eiEvent and oadr_event.eiEvent.eventDescriptor:
                    event_id = oadr_event.eiEvent.eventDescriptor.eventID
                    modification_number = oadr_event.eiEvent.eventDescriptor.modificationNumber
                else:
                    event_id = None
                    modification_number = None
                error_event = EiEvent(self.oadr_current_request_id, event_id)
                error_event.modification_number = modification_number
                self.send_oadr_created_event(error_event,
                                             error_code=err.error_code or OADR_BAD_DATA,
                                             error_message=err.message)
            except Exception as err:
                _log.warning('Unanticipated error during event processing: {}'.format(err))
                self.send_oadr_response(err.message, OADR_BAD_DATA)

        for agent_event in self._get_events():
            if agent_event.event_id not in oadr_event_ids:
                # "Implied cancel:"
                # OADR rule 61: If the VTN request omitted an active event, cancel it.
                # Also, think about whether to alert the VTN about this cancellation by sending it an oadrCreatedEvent.
                _log.debug('Event ID {} not in distributeEvent: canceling it.'.format(agent_event.event_id))
                self.handle_event_cancellation(agent_event, 'never')
    
    def handle_oadrEvent(self, oadr_event):
        _log.info("hadnling oadrEvent")
        event = None
        return event
                
    def check_eiResponse(self, ei_response):
        """
            An eiResponse can appear in multiple kinds of VTN requests.

            If an eiResponse has been received, check for a '200' (OK) response code.
            If any other code is received, the VTN is reporting an error -- log it and raise an exception.

        @param ei_response: (eiResponseType) The VTN's eiResponse.
        """
        self.oadr_current_request_id = ei_response.requestID
        response_code = ei_response.get_responseCode()
        response_description = ei_response.get_responseDescription()
        if response_code != OADR_VALID_RESPONSE:
            error_text = 'Error response from VTN, code={}, description={}'.format(response_code, response_description)
            _log.error(error_text)
            raise OpenADRInternalException(error_text, response_code)

    def _get_events(self, event_id=None, in_progress_only=True, started_after=None, end_time_before=None):
        """
            Return a list of EiEvents. (internal method)

            By default, return only event requests with status=active or status=unresponded.

            If an event's status=active, a DR event is currently in progress.

        @param event_id: (String) Default None.
        @param in_progress_only: (Boolean) Default True.
        @param started_after: (DateTime) Default None.
        @param end_time_before: (DateTime) Default None.
        @return: A list of EiEvents.
        """
        return {}
        
if __name__ == "__main__":
    setup(hass=None, config=None)
