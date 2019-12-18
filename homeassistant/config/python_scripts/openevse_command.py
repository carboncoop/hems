# openevse_command
# Map openevse commands to a single command topic so they work like HA expects them too and like Shellies/Sonoff/ESPhome.

# Fake main

ATTR_ID = 'id'
ATTR_CMD = 'command'
ATTR_PARAMS = 'command_params'

openevse_id = data.get(ATTR_ID)
openevse_command = data.get(ATTR_CMD)
openevse_params = data.get(ATTR_PARAMS)

# MQTT params
retain = False
qos = 0

def send_command(openevse_id,command,params):
    logger.info("Sending openevse to command topic: "+"openevse-{}/rapi/in/${}".format(openevse_id,command)+str(params))
    service_data = {
        'topic': "openevse-{}/rapi/in/${}".format(openevse_id,command),
        'payload': params,
        'retain': retain,
        'qos': qos
    }
    hass.services.call('mqtt', 'publish', service_data, False)

# Command routing - add new supported commands here:
if openevse_command == "FE":
    send_command(openevse_id,openevse_command,openevse_params)
elif openevse_command == "FS":
    send_command(openevse_id,openevse_command,openevse_params)
else:
    logger.warning("OpenEVSE command not supported by command topic: {}".format(openevse_command))
