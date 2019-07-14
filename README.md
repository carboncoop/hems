Carbon Co-op Home Energy ManagementSystem
=========================================

This is the main repository for the HEMS software deployment. This currently 
consists of 

* A Home Assistant build with custom components:
  * Base configuration (homeassisstant/config/).  
  * VEN client (for connecting to DRMS/VTN) (homeassisstant/custom_components/openadr_ven).
  * DR scheduler component homeassisstant/custom_components/scheduler).
  * EV controller interfacer component (homeassisstant/custom_components/emonevse).
  * Shelly controller interfacer component (homeassisstant/custom_components/shelly).
  * Energy smart appliance entity for abstraction of interaction with 'smart appliances' (homeassisstant/custom_components/esa).
* Docker files for local builds (./docker) and those used by balena (./balena) including base configuration of MQTT broker.
* Gitlab CI/CD files.
* HEMS provisioning scripts (found in provisioning/).
* Documentation for hardware installations can be found in the main OpenDSR docs.

Note:

* The dev branch pushes to test installations.

* The master branch pushes to 'canary' installations in-field.

* A separate process schedules a deployment to all production HEMS.

Build and Deploy
================

Local dev (Run on a laptop - discouraged except for rapid HA UI work)
---------------------------------------------------------------------
`docker-compose -f ./docker/local.yml up`

Balena local (Run on a RPI3 on your desk - recommended)
-------------------------------------------------------
`balena push -s ./balena $RPI_IP_ADDRESS`

Balena deploy (Deploy to staging)
---------------------------------
`balena login`
`balena push -s ./balena carboncoop-hems-staging`
