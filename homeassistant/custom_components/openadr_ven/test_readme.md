Run it: `python3 test.py`

It tests the volttron agent not the HA component. Also we want to test it as a HA component

Right now it will only send and oadr_poll to the mock VTN and print out the response.

It needs some thinking to work out how to control VTN responses in order to fully test the VEN behaviour.



