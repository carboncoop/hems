This is the main repository for the HEMS software deployment. This currently 
consists of 

* A Home Assistant build with custom components:
  * Base configuration (homeassisstant/config/).  
  * VEN client (for connecting to DRMS/VTN) (homeassisstant/custom_components/openadr_ven).
  * DR scheduler component homeassisstant/custom_components/scheduler).
  * EV controller interfacer component (homeassisstant/custom_components/emonevse).
  * Shelly controller interfacer component (homeassisstant/custom_components/shelly).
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
