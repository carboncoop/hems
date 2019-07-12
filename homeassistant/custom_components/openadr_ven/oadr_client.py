import logging
from collections import namedtuple
from io import StringIO

import requests
import lxml.etree as etree_

from .oadr_builder import *
from .oadr_extractor import *
from .oadr_20b import parseString, oadrSignedObject
from .oadr_common import *
from .utils import get_aware_utc_now
logging.basicConfig()
logging.getLogger().setLevel(logging.DEBUG)

_log = logging.getLogger(__name__)
_log.setLevel('DEBUG')

__version__ = '1.0'

ENDPOINT_BASE = '/OpenADR2/Simple/2.0b/'
EIEVENT = ENDPOINT_BASE + 'EiEvent'
EIREPORT = ENDPOINT_BASE + 'EiReport'
EIREGISTERPARTY = ENDPOINT_BASE + 'EiRegisterParty'
POLL = ENDPOINT_BASE + 'OadrPoll'

Endpoint = namedtuple('Endpoint', ['url', 'callback'])
OPENADR_ENDPOINTS = {
    'EiEvent': Endpoint(url=EIEVENT, callback='push_request'),
    'EiReport': Endpoint(url=EIREPORT, callback='push_request'),
    'EiRegisterParty': Endpoint(url=EIREGISTERPARTY, callback='push_request')}

VTN_REQUESTS = {
    'oadrDistributeEvent': 'handle_oadr_distribute_event',
    'oadrRegisterReport': 'handle_oadr_register_report',
    'oadrRegisteredReport': 'handle_oadr_registered_report',
    'oadrCreateReport': 'handle_oadr_create_report',
    'oadrUpdatedReport': 'handle_oadr_updated_report',
    'oadrCancelReport': 'handle_oadr_cancel_report',
    'oadrResponse': 'handle_oadr_response',
    'oadrCreatedPartyRegistration': 'handle_oadr_created_party_registration'}

PROCESS_LOOP_FREQUENCY_SECS = 5
DEFAULT_REPORT_INTERVAL_SECS = 15
DEFAULT_OPT_IN_TIMEOUT_SECS = 30 * 60       # If no optIn timeout was configured, use 30 minutes.

# These parameters control behavior that is sometimes temporarily disabled during software development.
USE_REPORTS = True
SEND_POLL = True

_security_level="standard"
_last_poll=None
_oadr_current_service=POLL
_vtn_address="https://openadr-staging.carbon.coop"
_log_xml=True

def payload_element(signature_lxml, signed_object_lxml):
    """
        Construct and return an XML element for Payload.

        Append a child Signature element if one is provided.
        Append a child SignedObject element.

    @param signature_lxml: (Element or None) Signature element.
    @param signed_object_lxml: (Element) SignedObject element.
    @return: (Element) Payload element.
    """
    payload = etree_.Element("{http://openadr.org/oadr-2.0b/2012/07}oadrPayload",
                             nsmap=signed_object_lxml.nsmap)
    if signature_lxml:
        payload.append(signature_lxml)
    payload.append(signed_object_lxml)
    return payload

def calculate_signature(signed_object_xml):
        """
            Calculate a digital signature for the SignedObject to be sent to the VTN.

        @param signed_object_xml: (xml string) A SignedObject.
        @return: (lxml) A Signature and a SignedObject.
        """
        signed_object_lxml = etree_.fromstring(signed_object_xml)
        signed_object_lxml.set('Id', 'signedObject')
        # Use XMLSigner to create a Signature.
        # Use "detached method": the signature lives alonside the signed object in the XML element tree.
        # Use c14n "exclusive canonicalization": the signature is independent of namespace inclusion/exclusion.
        signer = signxml.XMLSigner(method=signxml.methods.detached,
                                   c14n_algorithm='http://www.w3.org/2001/10/xml-exc-c14n#')
        signature_lxml = signer.sign(signed_object_lxml,
                                     key=open(KEY_FILENAME, 'rb').read(),
                                     cert=open(CERT_FILENAME, 'rb').read(),
                                     key_name='123')
        # This generated Signature lacks the ReplayProtect property described in OpenADR profile spec section 10.6.3.
        return signature_lxml, signed_object_lxml

def vtn_request_element_name(signed_object):
    """Given a SignedObject from the VTN, return the element name of the request that it wraps."""
    non_null_elements = [name for name in VTN_REQUESTS.keys() if getattr(signed_object, name)]
    element_count = len(non_null_elements)
    if element_count == 1:
        return non_null_elements[0]
    else:
        if element_count == 0:
            error_msg = 'Bad request {}, supported types are {}'.format(signed_object, VTN_REQUESTS.keys())
        else:
            error_msg = 'Bad request {}, too many signedObject elements'.format(signed_object)
        raise OpenADRInterfaceException(error_msg, None)

def send_vtn_request(request_name, request_object, vtn_address):
        """
            Send a request to the VTN. If the VTN returns a non-empty response, service that request.

            Wrap the request in a SignedObject and then in Payload XML, and post it to the VTN via HTTP.
            If using high security, calculate a digital signature and include it in the request payload.

        @param request_name: (string) The name of the SignedObject attribute where the request is attached.
        @param request_object: (various oadr object types) The request to send.
        """
        signed_object = oadrSignedObject(**{request_name: request_object})
        try:
            # Export the SignedObject as an XML string.
            buff = StringIO()
            signed_object.export(buff, 1, pretty_print=True)
            signed_object_xml = buff.getvalue()
        except Exception as err:
            raise OpenADRInterfaceException('Error exporting the SignedObject: {}'.format(err), None)

        if _security_level == 'high':
            try:
                signature_lxml, signed_object_lxml = calculate_signature(signed_object_xml)
            except Exception as err:
                raise OpenADRInterfaceException('Error signing the SignedObject: {}'.format(err), None)
            payload_lxml = payload_element(signature_lxml, signed_object_lxml)
            try:
                # Verify that the payload, with signature, is well-formed and can be validated.
                signxml.XMLVerifier().verify(payload_lxml, ca_pem_file=VTN_CA_CERT_FILENAME)
            except Exception as err:
                raise OpenADRInterfaceException('Error verifying the SignedObject: {}'.format(err), None)
        else:
            signed_object_lxml = etree_.fromstring(signed_object_xml)
            payload_lxml = payload_element(None, signed_object_lxml)

        if _log_xml:
            _log.debug('VEN PAYLOAD:')
            _log.debug('\n{}'.format(etree_.tostring(payload_lxml, pretty_print=True)))

        # Post payload XML to the VTN as an HTTP request. Return the VTN's response, if any.
        endpoint = vtn_address + (_oadr_current_service or POLL)
        try:
            payload_xml = etree_.tostring(payload_lxml)
            # OADR rule 53: If simple HTTP mode is used, send the following headers: Host, Content-Length, Content-Type.
            # The EPRI VTN server responds with a 400 "bad request" if a "Host" header is sent.
            _log.debug('Posting VEN request to {}'.format(endpoint))
            response = requests.post(endpoint, data=payload_xml, headers={
                # "Host": endpoint,
                "Content-Length": str(len(payload_xml)),
                "Content-Type": "application/xml"})
            http_code = response.status_code
            if http_code == 200:
                if len(response.content) > 0:
                    #self.core.spawn(self.service_vtn_request, response.content)    # **HA**
                    service_vtn_request(response.content)
                else:
                    _log.warning('Received zero-length request from VTN')
            elif http_code == 204:
                # Empty response received. Take no action.
                _log.debug('Empty response received from {}'.format(endpoint))
            else:
                _log.error('Error in http request to {}: response={}'.format(endpoint, http_code), exc_info=True)
                raise OpenADRInterfaceException('Error in VTN request: {}'.format(http_code), None)
        except ConnectionError:
            _log.warning('ConnectionError in http request to {} (is the VTN offline?)'.format(endpoint))
            return None
        except Exception as err:
            raise OpenADRInterfaceException('Error posting OADR XML: {}'.format(err), None)

def service_vtn_request(self, request):
    """
        An HTTP request/response was received. Handle it.

        Event workflow (see OpenADR Profile Specification section 8.1)...

        Event poll / creation:
            (VEN) oadrPoll
            (VTN) oadrDistributeEvent (all events are included; one oadrEvent element per event)
            (VEN) oadrCreatedEvent with optIn/optOut (if events had oadrResponseRequired)
                    If "always", an oadrCreatedEvent must be sent for each event.
                    If "never", it was a "broadcast" event -- never create an event in response.
                    Otherwise, respond if event state (eventID, modificationNumber) has changed.
            (VTN) oadrResponse

        Event change:
            (VEN) oadrCreatedEvent (sent if the optIn/optOut status has changed)
            (VTN) oadrResponse

        Sample oadrDistributeEvent use case from the OpenADR Program Guide:

            Event:
                Notification: Day before event
                Start Time: midnight
                Duration: 24 hours
                Randomization: None
                Ramp Up: None
                Recovery: None
                Number of signals: 2
                Signal Name: simple
                    Signal Type: level
                    Units: LevN/A
                    Number of intervals: equal TOU Tier change in 24 hours (2 - 6)
                    Interval Duration(s): TOU tier active time frame (i.e. 6 hours)
                    Typical Interval Value(s): 0 - 4 mapped to TOU Tiers (0 - Cheapest Tier)
                    Signal Target: None
                Signal Name: ELECTRICITY_PRICE
                    Signal Type: price
                    Units: USD per Kwh
                    Number of intervals: equal TOU Tier changes in 24 hours (2 - 6)
                    Interval Duration(s): TOU tier active time frame (i.e. 6 hours)
                    Typical Interval Value(s): $0.10 to $1.00 (current tier rate)
                    Signal Target: None
                Event Targets: venID_1234
                Priority: 1
                VEN Response Required: always
                VEN Expected Response: optIn
            Reports:
                None

        Report workflow (see OpenADR Profile Specification section 8.3)...

        Report registration interaction:
            (VEN) oadrRegisterReport (METADATA report)
                VEN sends its reporting capabilities to VTN.
                Each report, identified by a reportSpecifierID, is described as elements and attributes.
            (VTN) oadrRegisteredReport (with optional oadrReportRequests)
                VTN acknowledges that capabilities have been registered.
                VTN optionally requests one or more reports by reportSpecifierID.
                Even if reports were previously requested, they should be requested again at this point.
            (VEN) oadrCreatedReport (if report requested)
                VEN acknowledges that it has received the report request and is generating the report.
                If any reports were pending delivery, they are included in the payload.
            (VTN) oadrResponse
                Why??

        Report creation interaction:
            (VTN) oadrCreateReport
                See above - this is like the "request" portion of oadrRegisteredReport
            (VEN) oadrCreatedReport
                See above.

        Report update interaction - this is the actual report:
            (VEN) oadrUpdateReport (report with reportRequestID and reportSpecifierID)
                Send a report update containing actual data values
            (VTN) oadrUpdatedReport (optional oadrCancelReport)
                Acknowledge report receipt, and optionally cancel the report

        Report cancellation:
            (VTN) oadrCancelReport (reportRequestID)
                This can be sent to cancel a report that is in progress.
                It should also be sent if the VEN keeps sending oadrUpdateReport
                    after an oadrUpdatedReport cancellation.
                If reportToFollow = True, the VEN is expected to send one final additional report.
            (VEN) oadrCanceledReport
                Acknowledge the cancellation.
                If any reports were pending delivery, they are included in the payload.

        Key elements in the METADATA payload:
            reportSpecifierID: Report identifier, used by subsequent oadrCreateReport requests
            rid: Data point identifier
                This VEN reports only two data points: baselinePower, actualPower
            Duration: the amount of time that data can be collected
            SamplingRate.oadrMinPeriod: maximum sampling frequency
            SamplingRate.oadrMaxPeriod: minimum sampling frequency
            SamplingRate.onChange: whether or not data is sampled as it changes

        For an oadrCreateReport example from the OpenADR Program Guide, see test/xml/sample_oadrCreateReport.xml.

    @param request: The request's XML payload.
    """
    try:
        if _log_xml:
            _log.debug('VTN PAYLOAD:')
            _log.debug('\n{}'.format(etree_.tostring(etree_.fromstring(request), pretty_print=True)))
        payload = parseString(request, silence=True)
        signed_object = payload.oadrSignedObject
        if signed_object is None:
            raise OpenADRInterfaceException('No SignedObject in payload', OADR_BAD_DATA)

        if _security_level == 'high':
            # At high security, the request is accompanied by a Signature.
            # (not implemented) The VEN should use a certificate authority to validate and decode the request.
            pass

        # Call an appropriate method to handle the VTN request.
        element_name = vtn_request_element_name(signed_object)
        _log.debug('VTN: {}'.format(element_name))
        request_object = getattr(signed_object, element_name)
        request_method = getattr(self, VTN_REQUESTS[element_name])
        request_method(request_object)

        if request_object.__class__.__name__ != 'oadrResponseType':
            # A non-default response was received from the VTN. Issue a followup poll request.
            send_oadr_poll()

    except OpenADRInternalException as err:
        if err.error_code == OADR_EMPTY_DISTRIBUTE_EVENT:
            _log.warning('Error handling VTN request: {}'.format(err))          # No need for a stack trace
        else:
            _log.warning('Error handling VTN request: {}'.format(err), exc_info=True)
    except OpenADRInterfaceException as err:
        _log.warning('Error handling VTN request: {}'.format(err), exc_info=True)
        # OADR rule 48: Log the validation failure, send an oadrResponse.eiResponse with an error code.
        send_oadr_response(err.message, err.error_code or OADR_BAD_DATA)
    except Exception as err:
        _log.error("Error handling VTN request: {}".format(err), exc_info=True)
        send_oadr_response(err.message, OADR_BAD_DATA)

def send_oadr_poll(ven_id,vtn_address):
    """Send oadrPoll to the VTN."""
    _log.debug('VEN: oadrPoll')
    _oadr_current_service = POLL
    _last_poll = get_aware_utc_now()
    send_vtn_request('oadrPoll', OadrPollBuilder(ven_id=ven_id).build(),vtn_address)

def send_oadr_response(self, response_description, response_code,vtn_address):
    """
        Send an oadrResponse to the VTN.

    @param response_description: (string The response description.
    @param response_code: (string) The response code, 200 if OK.
    """
    _log.debug('VEN: oadrResponse')
    builder = OadrResponseBuilder(response_code=response_code,
                                  response_description=response_description,
                                  request_id=self.oadr_current_request_id or '0',
                                  ven_id=self.ven_id)
    send_vtn_request('oadrResponse', builder.build(),vtn_address)

if __name__ == "__main__":
    send_oadr_poll("ven01",_vtn_address)
