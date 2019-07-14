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

# ***************** Handle Requests from the VTN to the VEN ********************

def handle_oadr_created_party_registration(self, oadr_created_party_registration):
    """
        The VTN has responded to an oadrCreatePartyRegistration by sending an oadrCreatedPartyRegistration.

    @param oadr_created_party_registration: The VTN's request.
    """
    self.oadr_current_service = EIREGISTERPARTY
    self.check_ei_response(oadr_created_party_registration.eiResponse)
    extractor = OadrCreatedPartyRegistrationExtractor(registration=oadr_created_party_registration)
    _log.info('***********')
    ven_id = extractor.extract_ven_id()
    if ven_id:
        _log.info('The VTN supplied {} as the ID of this VEN (ven_id).'.format(ven_id))
    poll_freq = extractor.extract_poll_freq()
    if poll_freq:
        _log.info('The VTN requested a poll frequency of {} (poll_interval_secs).'.format(poll_freq))
    vtn_id = extractor.extract_vtn_id()
    if vtn_id:
        _log.info('The VTN supplied {} as its ID (vtn_id).'.format(vtn_id))
    _log.info('Please set these values in the VEN agent config.')
    _log.info('Registration is complete. Set send_registration to False in the VEN config and restart the agent.')
    _log.info('***********')

def handle_oadr_distribute_event(self, oadr_distribute_event):
    """
        The VTN has responded to an oadrPoll by sending an oadrDistributeEvent.

        Create or update an event, then respond with oadrCreatedEvent.

        For sample XML, see test/xml/sample_oadrDistributeEvent.xml.

    @param oadr_distribute_event: (OadrDistributeEventType) The VTN's request.
    """
    self.oadr_current_service = EIEVENT
    self.oadr_current_request_id = None
    if getattr(oadr_distribute_event, 'eiResponse'):
        self.check_ei_response(oadr_distribute_event.eiResponse)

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
            event = self.handle_oadr_event(oadr_event)
            if event:
                oadr_event_ids.append(event.event_id)
        except OpenADRInterfaceException as err:
            # OADR rule 19: If a VTN message contains a mix of valid and invalid events,
            # respond to the valid ones. Don't reject the entire message due to invalid events.
            # OADR rule 48: Log the validation failure and send the error code in oadrCreatedEvent.eventResponse.
            # (The oadrCreatedEvent's eiResponse should contain a 200 -- normal -- status code.)
            _log.warning('Event error: {}'.format(err), exc_info=True)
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
            _log.warning('Unanticipated error during event processing: {}'.format(err), exc_info=True)
            self.send_oadr_response(err.message, OADR_BAD_DATA)

    for agent_event in self._get_events():
        if agent_event.event_id not in oadr_event_ids:
            # "Implied cancel:"
            # OADR rule 61: If the VTN request omitted an active event, cancel it.
            # Also, think about whether to alert the VTN about this cancellation by sending it an oadrCreatedEvent.
            _log.debug('Event ID {} not in distributeEvent: canceling it.'.format(agent_event.event_id))
            self.handle_event_cancellation(agent_event, 'never')

def handle_oadr_event(self, oadr_event):
    """
        An oadrEvent was received, usually as part of an oadrDistributeEvent. Handle the event creation/update.

        Respond with oadrCreatedEvent.

        For sample XML, see test/xml/sample_oadrDistributeEvent.xml.

    @param oadr_event: (OadrEventType) The VTN's request.
    @return: (EiEvent) The event that was created or updated.
    """

    def create_temp_event(received_ei_event):
        """Create a temporary EiEvent in preparation for an event creation or update."""
        event_descriptor = received_ei_event.eventDescriptor
        if event_descriptor is None:
            raise OpenADRInterfaceException('Missing eiEvent.eventDescriptor', OADR_BAD_DATA)
        event_id = event_descriptor.eventID
        if event_id is None:
            raise OpenADRInterfaceException('Missing eiEvent.eventDescriptor.eventID', OADR_BAD_DATA)
        _log.debug('Processing received event, ID = {}'.format(event_id))
        tmp_event = EiEvent(self.oadr_current_request_id, event_id)
        extractor = OadrEventExtractor(event=tmp_event, ei_event=received_ei_event)
        extractor.extract_event_descriptor()
        extractor.extract_active_period()
        extractor.extract_signals()
        return tmp_event

    def update_event(temp_event, event):
        """Update the current event based on the contents of temp_event."""
        _log.debug('Modification number has changed: {}'.format(temp_event.modification_number))
        # OADR rule 57: If modificationNumber increments, replace the event with the modified version.
        if event.opt_type == EiEvent.OPT_TYPE_OPT_OUT:
            # OADR rule 50: The VTN may continue to send events that the VEN has opted out of.
            pass  # Take no action, other than responding to the VTN.
        else:
            if temp_event.status == EiEvent.STATUS_CANCELED:
                if event.status != EiEvent.STATUS_CANCELED:
                    # OADR rule 59: The event was just canceled. Process an event cancellation.
                    self.handle_event_cancellation(event, response_required)
            else:
                event.copy_from_event(temp_event)
                # A VEN may ignore the received event status, calculating it based on the time.
                # OADR rule 66: Do not treat status == completed as a cancellation.
                if event.status == EiEvent.STATUS_CANCELED and temp_event.status != EiEvent.STATUS_CANCELED:
                    # If the VEN thinks the event is canceled and the VTN doesn't think that, un-cancel it.
                    event.status = temp_event.status
                self.commit()
                # Tell the VOLTTRON world about the event update.
                self.publish_event(event)

    def create_event(event):
        self.add_event(event)
        if event.status == EiEvent.STATUS_CANCELED:
            # OADR rule 60: Ignore a new event if it's cancelled - this is NOT a validation error.
            pass
        else:
            opt_deadline = utils.get_aware_utc_now() + timedelta(seconds=self.opt_in_timeout_secs)
            # self.core.schedule(opt_deadline, self.force_opt_type_decision, event.event_id)    # **HA**
            #_log.debug('Scheduled a default optIn/optOut decision for {}'.format(opt_deadline))    # **HA**
            _log.debug("Event arrived from VTN, What shall we do with it OpenDSR??? We should automatically opt-in. Be aware 'self.core.schedule()' commented")
            # **HA** ToDo: Opt in
            self.publish_event(event)  # Tell the VOLTTRON world about the event creation.

    # Create a temporary EiEvent, constructed from the OadrDistributeEventType.
    ei_event = oadr_event.eiEvent
    response_required = oadr_event.oadrResponseRequired

    if ei_event.eiTarget and ei_event.eiTarget.venID and self.ven_id not in ei_event.eiTarget.venID:
        # Rule 22: If an eiTarget is furnished, handle the event only if this venID is in the target list.
        event = None
    else:
        temp_event = create_temp_event(ei_event)
        event = self.get_event_for_id(temp_event.event_id)
        if event:
            if temp_event.modification_number < event.modification_number:
                _log.debug('Out-of-order modification number: {}'.format(temp_event.modification_number))
                # OADR rule 58: Respond with error code 450.
                raise OpenADRInterfaceException('Invalid modification number (too low)',
                                                OADR_MOD_NUMBER_OUT_OF_ORDER)
            elif temp_event.modification_number > event.modification_number:
                update_event(temp_event, event)
            else:
                _log.debug('No modification number change, taking no action')
        else:
            # OADR rule 56: If the received event has an unrecognized event_id, create a new event.
            _log.debug('Creating event for ID {}'.format(temp_event.event_id))
            event = temp_event
            create_event(event)

        if response_required == 'always':
            # OADR rule 12, 62: Send an oadrCreatedEvent if response_required == 'always'.
            # OADR rule 12, 62: If response_required == 'never', do not send an oadrCreatedEvent.
            self.send_oadr_created_event(event)

    return event

def handle_event_cancellation(self, event, response_required):
    """
        An event was canceled by the VTN. Update local state and publish the news.

    @param event: (EiEvent) The event that was canceled.
    @param response_required: (string) Indicates when the VTN expects a confirmation/response to its request.
    """
    if event.start_after:
        # OADR rule 65: If the event has a startAfter value,
        # schedule cancellation for a random future time between now and (now + startAfter).
        max_delay = isodate.parse_duration(event.start_after)
        cancel_time = utils.get_aware_utc_now() + timedelta(seconds=(max_delay.seconds * random.random()))
        self.core.schedule(cancel_time, self._handle_event_cancellation, event, response_required)
    else:
        self._handle_event_cancellation(event, response_required)

def _handle_event_cancellation(self, event, response_required):
    """
        (Internal) An event was canceled by the VTN. Update local state and publish the news.

    @param event: (EiEvent) The event that was canceled.
    @param response_required: (string) Indicates when the VTN expects a confirmation/response to its request.
    """
    event.status = EiEvent.STATUS_CANCELED
    if response_required != 'never':
        # OADR rule 36: If response_required != never, confirm cancellation with optType = optIn.
        event.optType = event.OPT_TYPE_OPT_IN
    self.commit()
    self.publish_event(event)       # Tell VOLTTRON agents about the cancellation.

def handle_oadr_register_report(self, request):
    """
        The VTN is sending METADATA, registering the reports that it can send to the VEN.

        Send no response -- the VEN doesn't want any of the VTN's crumby reports.

    @param request: The VTN's request.
    """
    self.oadr_current_service = EIREPORT
    self.oadr_current_request_id = None
    # OADR rule 301: Sent when the VTN wakes up.
    pass

def handle_oadr_registered_report(self, oadr_registered_report):
    """
        The VTN acknowledged receipt of the METADATA in oadrRegisterReport.

        If the VTN requested any reports (by specifier ID), create them.
        Send an oadrCreatedReport acknowledgment for each request.

    @param oadr_registered_report: (oadrRegisteredReportType) The VTN's request.
    """
    self.oadr_current_service = EIREPORT
    self.check_ei_response(oadr_registered_report.eiResponse)
    self.create_or_update_reports(oadr_registered_report.oadrReportRequest)

def handle_oadr_create_report(self, oadr_create_report):
    """
        Handle an oadrCreateReport request from the VTN.

        The request could have arrived in response to a poll,
        or it could have been part of an oadrRegisteredReport response.

        Create a report for each oadrReportRequest in the list, sending an oadrCreatedReport in response.

    @param oadr_create_report: The VTN's oadrCreateReport request.
    """
    self.oadr_current_service = EIREPORT
    self.oadr_current_request_id = None
    self.create_or_update_reports(oadr_create_report.oadrReportRequest)

def handle_oadr_updated_report(self, oadr_updated_report):
    """
        The VTN acknowledged receipt of an oadrUpdatedReport, and may have sent a report cancellation.

        Check for report cancellation, and cancel the report if necessary. No need to send a response to the VTN.

    @param oadr_updated_report: The VTN's request.
    """
    self.oadr_current_service = EIREPORT
    self.check_ei_response(oadr_updated_report.eiResponse)
    oadr_cancel_report = oadr_updated_report.oadrCancelReport
    if oadr_cancel_report:
        self.cancel_report(oadr_cancel_report.reportRequestID, acknowledge=False)

def handle_oadr_cancel_report(self, oadr_cancel_report):
    """
        The VTN responded to an oadrPoll by requesting a report cancellation.

        Respond by canceling the report, then send oadrCanceledReport to the VTN.

    @param oadr_cancel_report: (oadrCancelReportType) The VTN's request.
    """
    self.oadr_current_service = EIREPORT
    self.oadr_current_request_id = oadr_cancel_report.requestID
    self.cancel_report(oadr_cancel_report.reportRequestID, acknowledge=True)

def handle_oadr_response(self, oadr_response):
    """
        The VTN has acknowledged a VEN request such as oadrCreatedReport.

        No response is needed.

    @param oadr_response: The VTN's request.
    """
    self.check_ei_response(oadr_response.eiResponse)

def check_ei_response(self, ei_response):
    """
        An eiResponse can appear in multiple kinds of VTN requests.

        If an eiResponse has been received, check for a '200' (OK) response code.
        If any other code is received, the VTN is reporting an error -- log it and raise an exception.

    @param ei_response: (eiResponseType) The VTN's eiResponse.
    """
    self.oadr_current_request_id = ei_response.requestID
    response_code, response_description = OadrResponseExtractor(ei_response=ei_response).extract()
    if response_code != OADR_VALID_RESPONSE:
        error_text = 'Error response from VTN, code={}, description={}'.format(response_code, response_description)
        _log.error(error_text)
        raise OpenADRInternalException(error_text, response_code)

def create_or_update_reports(self, report_list):
    """
        Process report creation/update requests from the VTN (which could have arrived in different payloads).

        The requests could have arrived in response to a poll,
        or they could have been part of an oadrRegisteredReport response.

        Create/Update reports, and publish info about them on the volttron message bus.
        Send an oadrCreatedReport response to the VTN for each report.

    @param report_list: A list of oadrReportRequest. Can be None.
    """

    def create_temp_rpt(report_request):
        """Validate the report request, creating a temporary EiReport instance in the process."""
        extractor = OadrReportExtractor(request=report_request)
        tmp_report = EiReport(None,
                              extractor.extract_report_request_id(),
                              extractor.extract_specifier_id())
        rpt_params = self.report_parameters.get(tmp_report.report_specifier_id, None)
        if rpt_params is None:
            err_msg = 'No parameters found for report with specifier ID {}'.format(tmp_report.report_specifier_id)
            _log.error(err_msg)
            raise OpenADRInterfaceException(err_msg, OADR_BAD_DATA)
        extractor.report_parameters = rpt_params
        extractor.report = tmp_report
        extractor.extract_report()
        return tmp_report

    def update_rpt(tmp_rpt, rpt):
        """If the report changed, update its parameters in the database, and publish them on the message bus."""
        if rpt.report_specifier_id != tmp_rpt.report_specifier_id \
                or rpt.start_time != tmp_rpt.start_time \
                or rpt.end_time != tmp_rpt.end_time \
                or rpt.interval_secs != tmp_rpt.interval_secs:
            rpt.copy_from_report(tmp_rpt)
            self.commit()
            self.publish_telemetry_parameters_for_report(rpt)

    def create_rpt(tmp_rpt):
        """Store the new report request in the database, and publish it on the message bus."""
        self.add_report(tmp_rpt)
        self.publish_telemetry_parameters_for_report(tmp_rpt)

    def cancel_rpt(rpt):
        """A report cancellation was received. Process it and notify interested parties."""
        rpt.status = rpt.STATUS_CANCELED
        self.commit()
        self.publish_telemetry_parameters_for_report(rpt)

    oadr_report_request_ids = []

    try:
        if report_list:
            for oadr_report_request in report_list:
                temp_report = create_temp_rpt(oadr_report_request)
                existing_report = self.get_report_for_report_request_id(temp_report.report_request_id)
                if temp_report.status == temp_report.STATUS_CANCELED:
                    if existing_report:
                        oadr_report_request_ids.append(temp_report.report_request_id)
                        cancel_rpt(existing_report)
                        self.send_oadr_created_report(oadr_report_request)
                    else:
                        # Received notification of a new report, but it's already canceled. Take no action.
                        pass
                else:
                    oadr_report_request_ids.append(temp_report.report_request_id)
                    if temp_report.report_specifier_id == 'METADATA':
                        # Rule 301/327: If the request's specifierID is 'METADATA', send an oadrRegisterReport.
                        self.send_oadr_created_report(oadr_report_request)
                        self.send_oadr_register_report()
                    elif existing_report:
                        update_rpt(temp_report, existing_report)
                        self.send_oadr_created_report(oadr_report_request)
                    else:
                        create_rpt(temp_report)
                        self.send_oadr_created_report(oadr_report_request)
    except OpenADRInterfaceException as err:
        # If a VTN message contains a mix of valid and invalid reports, respond to the valid ones.
        # Don't reject the entire message due to an invalid report.
        _log.warning('Report error: {}'.format(err), exc_info=True)
        self.send_oadr_response(err.message, err.error_code or OADR_BAD_DATA)
    except Exception as err:
        _log.warning('Unanticipated error during report processing: {}'.format(err), exc_info=True)
        self.send_oadr_response(err.message, OADR_BAD_DATA)

    all_active_reports = self._get_reports()
    for agent_report in all_active_reports:
        if agent_report.report_request_id not in oadr_report_request_ids:
            # If the VTN's request omitted an active report, treat it as an implied cancellation.
            report_request_id = agent_report.report_request_id
            _log.debug('Report request ID {} not sent by VTN, canceling the report.'.format(report_request_id))
            self.cancel_report(report_request_id, acknowledge=True)

def cancel_report(self, report_request_id, acknowledge=False):
    """
        The VTN asked to cancel a report, in response to either report telemetry or an oadrPoll. Cancel it.

    @param report_request_id: (string) The report_request_id of the report to be canceled.
    @param acknowledge: (boolean) If True, send an oadrCanceledReport acknowledgment to the VTN.
    """
    if report_request_id is None:
        raise OpenADRInterfaceException('Missing oadrCancelReport.reportRequestID', OADR_BAD_DATA)
    report = self.get_report_for_report_request_id(report_request_id)
    if report:
        report.status = report.STATUS_CANCELED
        self.commit()
        self.publish_telemetry_parameters_for_report(report)
        if acknowledge:
            self.send_oadr_canceled_report(report_request_id)
    else:
        # The VEN got asked to cancel a report that it doesn't have. Do nothing.
        pass

# ***************** Send Requests from the VEN to the VTN ********************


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
                    service_vtn_request(response.content,vtn_address)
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

def service_vtn_request(request,vtn_address):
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
        request_method = getattr(VTN_REQUESTS[element_name])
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
        send_oadr_response(err.message, err.error_code or OADR_BAD_DATA,vtn_address)
    except Exception as err:
        _log.error("Error handling VTN request: {}".format(err), exc_info=True)
        send_oadr_response('459', OADR_BAD_DATA,vtn_address)

def send_oadr_poll(ven_id,vtn_address):
    """Send oadrPoll to the VTN."""
    _log.debug('VEN: oadrPoll')
    _oadr_current_service = POLL
    _last_poll = get_aware_utc_now()
    send_vtn_request('oadrPoll', OadrPollBuilder(ven_id=ven_id).build(),vtn_address)

def send_oadr_response(response_description, response_code,vtn_address):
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
