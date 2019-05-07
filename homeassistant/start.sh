#!/bin/bash

# Mount external usb drive keep while working in #2
mkdir -p /mnt/storage && mount /mnt/storage 

# Always leave as last line
python -m homeassistant --config /config




