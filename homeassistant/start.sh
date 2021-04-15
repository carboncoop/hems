#!/bin/bash
touch /config/.storage/automations.yaml

mkdir -p /config/.storage/user
touch /config/.storage/user/octopus.yaml

export HC_BASEPATH=/config/.storage/user
export HC_ENFORCE_BASEPATH=True

nohup hass-configurator &
python3 -m homeassistant --config /config --debug

