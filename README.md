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

Creating the build/base images (must be done if deps/requirements updated)
--------------------------------------------------------------------------
```
docker-compose -f ./docker/build.amd64.alpine.yml
docker-compose -f ./docker/build.raspberrypi3.alpine.yml
docker login
docker push carboncoop/intel-nuc-alpine-hems-ha-build
docker push carboncoop/raspberrypi3-alpine-hems-ha-build
```

Local development on laptop (Run on a laptop - discouraged except for rapid HA UI work)
---------------------------------------------------------------------------------------
`docker-compose -f ./docker/local.yml up --build`

Balena local build & deploy to a single device (e.g. RPI3 on your desk)
----------------------------------------------------------------------
```
balena push $RPI_IP_ADDRESS`
```
Balena remote build & deploy  (e.g. all staging devices)
--------------------------------------------------------
```
balena login
balena push carboncoop-hems-staging
```
