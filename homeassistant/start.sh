#!/bin/bash
touch /config/.storage/automations.yaml

mkdir -p /config/.storage/octopus
touch /config/.storage/octopus/octopus.yaml

export HC_BASEPATH=/config/.storage/octopus
export HC_ENFORCE_BASEPATH=True

nohup hass-configurator &
python3 -m homeassistant --config /config --debug

