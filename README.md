This is the main repository for the HEMS software deployment. This currently 
consists of 

* A Home Assistant build with custom components:
  * Base configuration.  
  * VEN client (for connecting to DRMS/VTN).
  * DR scheduler component.
  * EV controller interfacer component .
  * Shelly controller interfacer component
* Deployment configurations for:
  * emonEVSE.
  * Immersion heater without diverter.
  * Immersion heater with diverter.
  * Storage heaters.
* Docker files used by balena Including configuraiton of MQTT broker.
* Gitlab CI/CD files.

The dev branch pushes to test installations.

The master branch pushes to 'canary' installations in-field.

A separate process triggers a deployment to production HEMS.