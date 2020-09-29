#!/bin/bash
touch /config/.storage/automations.yaml
python3 -m homeassistant --config /config --debug

