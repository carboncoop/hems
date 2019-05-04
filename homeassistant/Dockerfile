FROM homeassistant/raspberrypi3-homeassistant

# Copy the config files that configuration.yaml includes
COPY ./customize.yaml customize.yaml 
COPY ./groups.yaml groups.yaml
COPY ./scripts.yaml scripts.yaml
COPY ./automations.yaml automations.yaml

# Copy any components we may make
# This will break when ever python version changes
COPY ./components /usr/local/lib/python3.7/site-packages/homeassistant/components
