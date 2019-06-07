import oadr_20b
import pdb

def send_response(response):
    
    print "Content-type:application/xml"    # xml is following
    print                                   # blank line, end of headers
    
    if response == "oadrResponse_OK":
        print '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        print '<oadr:oadrPayload xmlns:oadr="http://openadr.org/oadr-2.0b/2012/07" xmlns:ds="http://www.w3.org/2000/09/xmldsig#">'
        print '    <oadr:oadrSignedObject xmlns:oadr="http://openadr.org/oadr-2.0b/2012/07">'
        print '        <oadr:oadrResponse xmlns:oadr="http://openadr.org/oadr-2.0b/2012/07" xmlns:ei="http://docs.oasis-open.org/ns/energyinterop/201110" schemaVersion="2.0b">'
        print '            <ei:eiResponse xmlns:oadr="http://openadr.org/oadr-2.0b/2012/07" xmlns:ei="http://docs.oasis-open.org/ns/energyinterop/201110" xmlns:pyld="http://docs.oasis-open.org/ns/energyinterop/201110/payloads">'
        print '                <ei:responseCode>200</ei:responseCode>'
        print '                <pyld:requestID>300</pyld:requestID>'
        print '            </ei:eiResponse>'
        print '        </oadr:oadrResponse>'
        print '    </oadr:oadrSignedObject>'
        print '</oadr:oadrPayload>'
        
    elif response == "oadrCreateReport_incomplete":
        print '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        print '<oadr:oadrPayload xmlns:oadr="http://openadr.org/oadr-2.0b/2012/07" xmlns:ds="http://www.w3.org/2000/09/xmldsig#"  xmlns:ei="http://docs.oasis-open.org/ns/energyinterop/201110" xmlns:pyld="http://docs.oasis-open.org/ns/energyinterop/201110/payloads">'
        print '    <oadr:oadrSignedObject>'
        print '         <oadr:oadrCreateReport xmlns:ei="http://docs.oasis-open.org/ns/energyinterop/201110">'
        print '             <pyld:requestID>ReportReqID130615_192625_230</pyld:requestID>'
        print '             <oadr:oadrReportRequest></oadr:oadrReportRequest>'
        print '             <ei:venID>1</ei:venID>'
        print '         </oadr:oadrCreateReport>'
        print '    </oadr:oadrSignedObject>'
        print '</oadr:oadrPayload>'
        
    elif response == "oadrNotRecognizedResponse":
        print '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        print '<oadr:oadrPayload xmlns:oadr="http://openadr.org/oadr-2.0b/2012/07" xmlns:ds="http://www.w3.org/2000/09/xmldsig#"  xmlns:ei="http://docs.oasis-open.org/ns/energyinterop/201110" xmlns:pyld="http://docs.oasis-open.org/ns/energyinterop/201110/payloads">'
        print '    <oadr:oadrSignedObject>'
        print '         <oadr:oadrNotRecognizedResponse></oadr:oadrNotRecognizedResponse>'
        print '    </oadr:oadrSignedObject>'
        print '</oadr:oadrPayload>'
        
    elif response == "oadrDistributeEvent":
        with open("cgi-bin/xml/oadrDistributeEvent.xml", 'rb') as xml_file:
            xml_string = xml_file.read()
            print xml_string

if __name__ == "__main__":
    reply()
