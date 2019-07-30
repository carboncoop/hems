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
There are several options for development which suit different workflows and depend on the task at hand.

Local development on laptop (run directly on your laptop)
---------------------------------------------------------------------------------------
Build the base image (only needs to be done if the wheel build or non-python dependencies change):
```
docker-compose -f ./docker/build.alpine.yml build
```
Build the runtime image:
```
docker-compose -f ./docker/local.yml up --build`
```

Balena local build & deploy to a single device (e.g. RPI3 on your desk)
----------------------------------------------------------------------
```
balena push $RPI_IP_ADDRESS`
```

Balena remote build & deploy (e.g. all staging devices)
--------------------------------------------------------
```
balena login
balena push carboncoop-hems-staging
```

Pipeline build
--------------
A commit to the dev/master branch will trigger a pipeline build. In both cases an SD card image is produced containing the latest application version and archived on S3 for use in provisioning.

Pushes to the 'dev' branch will goto all test bench setups. Pushes to 'master' will goto canary installations not the whole device fleet.

Pipeline builds take about 5 minutes to be deployed to devices.
