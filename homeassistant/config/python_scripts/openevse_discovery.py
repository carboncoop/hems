"""
This script adds MQTT discovery support for the emonEVSE. It is 95% based on something similar for Shelly wifi relays!

Arguments:
 - discovery_prefix:    - discovery prefix in HA, default 'homeassistant',
                          optional
 - id                   - Shelly ID
 - mac                  - Shelly MAC address
 - fw_ver               - Shelly firmware version (optional)
 - temp_unit            - C for Celsius, F for Farenhait, default C (optional)
 - list of shelies relays and components for them, only for devices with relays
                          (optional), by default all relays are added as
                          switches.

Default configuration
Automations:
- id: openevse_announce
  alias: 'OpenEVSE Announce'
  trigger:
    - platform: homeassistant
      event: start
  action:
    service: mqtt.publish
    data:
      topic: openevse/command
      payload: announce

- id: 'openevse_discovery'
  alias: 'OpenEVSE Discovery'
  trigger:
  - platform: mqtt
    topic: openevse/announce
  action:
    service: python_script.openevse_discovery
    data_template:
      id: '{{ trigger.payload_json.id }}'
      mac: '{{ trigger.payload_json.mac }}'
      fw_ver: '{{ trigger.payload_json.fw_ver }}'

custom_updater:
  track:
    - python_scripts
  python_script_urls:
    - https://raw.githubusercontent.com/bieniu/home-assistant-config/master/python_scripts/python_scripts.json
    
** EVSE status updates look like
openevse/amp 0
openevse/wh 0
openevse/temp1 260
openevse/temp2 -2560
openevse/temp3 -2560
openevse/pilot 32
openevse/state 1
openevse/freeram 27352
openevse/divertmode 1
"""

VERSION = '0.1.0'

ATTR_DEVELOP = 'develop'

ATTR_ID = 'id'
ATTR_MAC = 'mac'
ATTR_FW_VER = 'fw_ver'
ATTR_DISCOVERY_PREFIX = 'discovery_prefix'
ATTR_TEMP_UNIT = 'temp_unit'
ATTR_QOS = 'qos'

ATTR_TEMPLATE_TEMPERATURE = '{{ value | float | round(1) }}'
ATTR_TEMPLATE_HUMIDITY = '{{ value | float | round(1) }}'
ATTR_TEMPLATE_LUX = '{{ value | float | round }}'
ATTR_TEMPLATE_POWER = '{{ value | float | round(1) }}'
ATTR_TEMPLATE_REACTIVE_POWER = '{{ value | float | round(1) }}'
ATTR_TEMPLATE_VOLTAGE = '{{ value | float | round(1) }}'
ATTR_TEMPLATE_CURRENT = '{{ value | float | round(1) }}'
ATTR_TEMPLATE_ENERGY = '{{ (value | float / 60 / 1000) | round(2) }}'
ATTR_TEMPLATE_BATTERY = '{{ value | float | round }}'
ATTR_TEMPLATE_OVERPOWER = '{{ value_json.overpower }}'

ATTR_MANUFACTURER = 'OpenEVSE'
ATTR_MODEL_OPENEVSE_1 = 'OpenEVSE1'
ATTR_MODEL_EMONEVSE_1 = 'emonEVSE1'
ATTR_OPENEVSE = 'OpenEVSE'
ATTR_EMONEVSE = 'emonEVSE'
ATTR_TEMPERATURE = 'temperature'
ATTR_HUMIDITY = 'humidity'
ATTR_BATTERY = 'battery'
ATTR_POWER = 'power'
ATTR_REACTIVE_POWER = 'reactive_power'
ATTR_VOLTAGE = 'voltage'
ATTR_ENERGY = 'wh'
ATTR_CURRENT = 'amp'
ATTR_SWITCH = 'switch'
ATTR_CHARGER = 'charger'
ATTR_INPUT = 'input'
ATTR_LONGPUSH = 'longpush'
ATTR_OVERTEMPERATURE = 'overtemperature'
ATTR_OVERPOWER = 'overpower'
ATTR_HEAT = 'heat'
ATTR_COVER = 'cover'
ATTR_UNIT_W = 'W'
ATTR_UNIT_KWH = 'kWh'
ATTR_UNIT_WH = 'Wh'
ATTR_UNIT_V = 'V'
ATTR_UNIT_A = 'A'
ATTR_UNIT_VAR = 'VAR'
ATTR_UNIT_PERCENT = '%'
ATTR_UNIT_CELSIUS = '°C'
ATTR_UNIT_FARENHEIT = '°F'
ATTR_ON = 'on'
ATTR_OFF = 'off'
ATTR_TRUE_FALSE_PAYLOAD = {ATTR_ON: 'true', ATTR_OFF: 'false'}
ATTR_1_0_PAYLOAD = {ATTR_ON: '1', ATTR_OFF: '0'}
ATTR_EXPIRE_AFTER = '7200'

develop = False
retain = True
qos = 0
roller_mode = False

id = data.get(ATTR_ID)
mac = data.get(ATTR_MAC)
fw_ver = data.get(ATTR_FW_VER)
try:
    if data.get(ATTR_QOS):
        if int(data.get(ATTR_QOS)) in [0, 1, 2]:
            qos = int(data.get(ATTR_QOS))
        else:
            raise ValueError
except ValueError:
    logger.error("Wrong qos argument! Should be 0, 1 or 2. The default \
                        value 0 was used.")
temp_unit = ATTR_UNIT_CELSIUS
if data.get(ATTR_TEMP_UNIT) is not None:
    if data.get(ATTR_TEMP_UNIT) == 'F':
        temp_unit = ATTR_UNIT_FARENHEIT
disc_prefix = 'homeassistant'
if data.get(ATTR_DISCOVERY_PREFIX) is not None:
    disc_prefix = data.get(ATTR_DISCOVERY_PREFIX)

if data.get(ATTR_DEVELOP) is not None:
    develop = data.get(ATTR_DEVELOP)
if develop:
    disc_prefix = 'develop'
    retain = False
    logger.error("DEVELOP MODE !!!")

if id == '' or mac == '':
    logger.error("Expected id and mac as arguments.")
else:
    
    # Initialise 
    relays = 0
    meters = 0
    relay_components = [ATTR_SWITCH]
    config_component = ATTR_SWITCH
    relays_sensors = []
    relays_sensors_units = []
    relays_sensors_templates = []
    relays_sensors_classes = []
    relays_bin_sensors = []
    relays_bin_sensors_payload = []
    sensors = []
    sensors_units = []
    sensors_templates = []
    sensors_classes = []
    bin_sensors = []
    bin_sensors_classes = []
    battery_powered = False

    model = ATTR_MODEL_EMONEVSE_1
    # Relay configuration
    relays = 1
    relays_sensors = [ATTR_CURRENT, ATTR_ENERGY]
    relays_sensors_units = [ATTR_UNIT_A, ATTR_UNIT_WH]
    relays_sensors_classes = [ATTR_POWER, ATTR_POWER]
    relays_sensors_templates = [
        ATTR_TEMPLATE_CURRENT,
        ATTR_TEMPLATE_ENERGY
    ]
    relays_bin_sensors = []
    relays_bin_sensors_payload = []
    
    # Sensor configuration
    sensors = [ATTR_TEMPERATURE,ATTR_TEMPERATURE,ATTR_TEMPERATURE]
    sensors_classes = sensors
    sensors_units = [temp_unit,temp_unit,temp_unit]
    sensors_templates = [ATTR_TEMPLATE_TEMPERATURE,ATTR_TEMPLATE_TEMPERATURE,ATTR_TEMPLATE_TEMPERATURE]
    
    # Binary sensors configuration        
    bin_sensors = []
    bin_sensors_classes = []
    bin_sensors_payload = []

    # Meters configuration
    meters = 0
    meters_sensors = [ATTR_POWER, ATTR_REACTIVE_POWER, ATTR_VOLTAGE]
    meters_sensors_units = [ATTR_UNIT_W, ATTR_UNIT_VAR, ATTR_UNIT_V]
    meters_sensors_classes = [ATTR_POWER, '', '']
    meters_sensors_templates = [
        ATTR_TEMPLATE_POWER,
        ATTR_TEMPLATE_REACTIVE_POWER,
        ATTR_TEMPLATE_VOLTAGE
    ]

    # Add relay devices
    for relay_id in range(0, relays):
        device_name = '{} {}'.format(model, id.split('-')[-1])
        relay_name = '{} OpenEVSE Enable/Sleep {}'.format(device_name, relay_id)
        default_topic = 'openevse/'
        state_topic = '~state'
        command_topic = '~sleep'
        unique_id = '{}-relay-{}'.format(id, relay_id)
        if data.get(unique_id):
            config_component = data.get(unique_id)
        elif data.get(unique_id.lower()):
            config_component = data.get(unique_id.lower())
        for component in relay_components:
            config_topic = '{}/{}/{}-relay-{}/config'.format(
                disc_prefix,
                component,
                id,
                relay_id
            )
            if component == config_component:
                payload = '{\"name\":\"' + relay_name + '\",' \
                    '\"cmd_t\":\"' + command_topic + '\",' \
                    '\"pl_off\":\"OFF\",' \
                    '\"pl_on\":\"ON\",' \
                    '\"uniq_id\":\"' + unique_id + '\",' \
                    '\"qos\":\"' + str(qos) + '\",' \
                    '\"dev\": {\"ids\": [\"' + mac + '\"],' \
                    '\"name\":\"' + device_name + '\",' \
                    '\"mdl\":\"' + model + '\",' \
                    '\"sw\":\"' + fw_ver + '\",' \
                    '\"mf\":\"' + ATTR_MANUFACTURER + '\"},' \
                    '\"~\":\"' + default_topic + '\"}'
            else:
                payload = ''
            service_data = {
                'topic': config_topic,
                'payload': payload,
                'retain': retain,
                'qos': qos
            }
            hass.services.call('mqtt', 'publish', service_data, False)

        # Add sensors associated with relay state
        for sensor_id in range(0, len(relays_sensors)):
            unique_id = '{}-relay-{}-{}'.format(
                id,
                relays_sensors[sensor_id],
                relay_id
                )
            config_topic = '{}/sensor/{}-{}-{}/config'.format(
                disc_prefix,
                id,
                relays_sensors[sensor_id],
                relay_id
            )
            sensor_name = '{} {} {}'.format(
                device_name,
                relays_sensors[sensor_id].capitalize(),
                relay_id
            )
            state_topic = '~{}'.format(
                relays_sensors[sensor_id]
            )
            
            payload = '{\"name\":\"' + sensor_name + '\",' \
                '\"stat_t\":\"' + state_topic + '\",' \
                '\"unit_of_meas\":\"' + relays_sensors_units[sensor_id] + '\",' \
                '\"dev_cla\":\"' + relays_sensors_classes[sensor_id] + '\",' \
                '\"val_tpl\":\"' + relays_sensors_templates[sensor_id] + '\",' \
                '\"pl_avail\":\"true\",' \
                '\"pl_not_avail\":\"false\",' \
                '\"uniq_id\":\"' + unique_id + '\",' \
                '\"qos\":\"' + str(qos) + '\",' \
                '\"dev\": {\"ids\": [\"' + mac + '\"],' \
                '\"name\":\"' + device_name + '\",' \
                '\"mdl\":\"' + model + '\",' \
                '\"sw\":\"' + fw_ver + '\",' \
                '\"mf\":\"' + ATTR_MANUFACTURER + '\"},' \
                '\"~\":\"' + default_topic + '\"}'
            
            service_data = {
                'topic': config_topic,
                'payload': payload,
                'retain': retain,
                'qos': qos
            }
            hass.services.call('mqtt', 'publish', service_data, False)
        
        # Add binary sensors associated with relay state
        for bin_sensor_id in range(0, len(relays_bin_sensors)):
            unique_id = '{}-{}-{}'.format(
                id,
                relays_bin_sensors[bin_sensor_id],
                relay_id
            )
            config_topic = '{}/binary_sensor/{}-{}-{}/config'.format(
                disc_prefix,
                id,
                relays_bin_sensors[bin_sensor_id],
                relay_id
            )
            sensor_name = '{} {} {}'.format(
                device_name,
                relays_bin_sensors[bin_sensor_id].capitalize(),
                relay_id
            )
            state_topic = '~{}'.format(
                relays_bin_sensors[bin_sensor_id],
            )
            payload = '{\"name\":\"' + sensor_name + '\",' \
                '\"stat_t\":\"' + state_topic + '\",' \
                '\"pl_on\":\"' + relays_bin_sensors_payload[bin_sensor_id][ATTR_ON] + '\",' \
                '\"pl_off\":\"' + relays_bin_sensors_payload[bin_sensor_id][ATTR_OFF] + '\",' \
                '\"pl_avail\":\"true\",' \
                '\"pl_not_avail\":\"false\",' \
                '\"uniq_id\":\"' + unique_id + '\",' \
                '\"qos\":\"' + str(qos) + '\",' \
                '\"dev\": {\"ids\": [\"' + mac + '\"],' \
                '\"name\":\"' + device_name + '\",' \
                '\"mdl\":\"' + model + '\",' \
                '\"sw\":\"' + fw_ver + '\",' \
                '\"mf\":\"' + ATTR_MANUFACTURER + '\"},' \
                '\"~\":\"' + default_topic + '\"}'
            service_data = {
                'topic': config_topic,
                'payload': payload,
                'retain': retain,
                'qos': qos
            }
            hass.services.call('mqtt', 'publish', service_data, False)

    # Add non-relay sensors
    for sensor_id in range(0, len(sensors)):
        device_name = '{} {}'.format(model, id.split('-')[-1])
        unique_id = '{}-{}'.format(id, sensors[sensor_id])
        config_topic = '{}/sensor/{}-{}/config'.format(
            disc_prefix,
            id,
            sensors[sensor_id]
        )
        default_topic = 'openevse/'
        sensor_name = '{} {}'.format(
            device_name,
            sensors[sensor_id].capitalize()
        )
        
        state_topic = '~{}'.format(sensors[sensor_id])
        
        payload = '{\"name\":\"' + sensor_name + '\",' \
            '\"stat_t\":\"' + state_topic + '\",' \
            '\"unit_of_meas\":\"' + sensors_units[sensor_id] + '\",' \
            '\"dev_cla\":\"' + sensors_classes[sensor_id] + '\",' \
            '\"val_tpl\":\"' + sensors_templates[sensor_id] + '\",' \
            '\"pl_avail\":\"true\",' \
            '\"pl_not_avail\":\"false\",' \
            '\"uniq_id\":\"' + unique_id + '\",' \
            '\"qos\":\"' + str(qos) + '\",' \
            '\"dev\": {\"ids\": [\"' + mac + '\"],' \
            '\"name\":\"' + device_name + '\",' \
            '\"mdl\":\"' + model + '\",' \
            '\"sw\":\"' + fw_ver + '\",' \
            '\"mf\":\"' + ATTR_MANUFACTURER + '\"},' \
            '\"~\":\"' + default_topic + '\"}'
            
        service_data = {
            'topic': config_topic,
            'payload': payload,
            'retain': retain,
            'qos': qos
        }
        hass.services.call('mqtt', 'publish', service_data, False)

    # Add non-relay binary sensors
    # for bin_sensor_id in range(0, len(bin_sensors)):
        # device_name = '{} {}'.format(model, id.split('-')[-1])
        # unique_id = '{}-{}'.format(id, bin_sensors[bin_sensor_id])
        # config_topic = '{}/binary_sensor/{}-{}/config'.format(
            # disc_prefix,
            # id,
            # bin_sensors[bin_sensor_id]
        # )
        # default_topic = 'openevse/{}/'.format(id)
        # availability_topic = '~online'
        # sensor_name = '{} {}'.format(
            # device_name,
            # bin_sensors[bin_sensor_id].capitalize()
        # )
        # if relays != 0:
            # state_topic = '~{}'.format(bin_sensors[bin_sensor_id])
        # else:
            # state_topic = '~sensor/{}'.format(bin_sensors[bin_sensor_id])
        # if battery_powered:
            # payload = '{\"name\":\"' + sensor_name + '\",' \
                # '\"stat_t\":\"' + state_topic + '\",' \
                # '\"pl_on\":\"' + bin_sensors_payload[bin_sensor_id][ATTR_ON] + '\",' \
                # '\"pl_off\":\"' + bin_sensors_payload[bin_sensor_id][ATTR_OFF] + '\",' \
                # '\"dev_cla\":\"' + bin_sensors_classes[bin_sensor_id] + '\",' \
                # '\"uniq_id\":\"' + unique_id + '\",' \
                # '\"qos\":\"' + str(qos) + '\",' \
                # '\"dev\": {\"ids\": [\"' + mac + '\"],' \
                # '\"name\":\"' + device_name + '\",' \
                # '\"mdl\":\"' + model + '\",' \
                # '\"sw\":\"' + fw_ver + '\",' \
                # '\"mf\":\"' + ATTR_MANUFACTURER + '\"},' \
                # '\"~\":\"' + default_topic + '\"}'
        # else:
            # payload = '{\"name\":\"' + sensor_name + '\",' \
                # '\"stat_t\":\"' + state_topic + '\",' \
                # '\"pl_on\":\"' + bin_sensors_payload[bin_sensor_id][ATTR_ON] + '\",' \
                # '\"pl_off\":\"' + bin_sensors_payload[bin_sensor_id][ATTR_OFF] + '\",' \
                # '\"avty_t\":\"' + availability_topic + '\",' \
                # '\"pl_avail\":\"true\",' \
                # '\"pl_not_avail\":\"false\",' \
                # '\"dev_cla\":\"' + bin_sensors_classes[bin_sensor_id] + '\",' \
                # '\"uniq_id\":\"' + unique_id + '\",' \
                # '\"qos\":\"' + str(qos) + '\",' \
                # '\"dev\": {\"ids\": [\"' + mac + '\"],' \
                # '\"name\":\"' + device_name + '\",' \
                # '\"mdl\":\"' + model + '\",' \
                # '\"sw\":\"' + fw_ver + '\",' \
                # '\"mf\":\"' + ATTR_MANUFACTURER + '\"},' \
                # '\"~\":\"' + default_topic + '\"}'
        # service_data = {
            # 'topic': config_topic,
            # 'payload': payload,
            # 'retain': retain,
            # 'qos': qos
        # }
        # hass.services.call('mqtt', 'publish', service_data, False)

    # for meter_id in range(0, meters):
        # device_name = '{} {}'.format(model, id.split('-')[-1])
        # meter_name = '{} Meter {}'.format(device_name, meter_id)
        # default_topic = 'openevse/{}/'.format(id)
        # state_topic = '~emeter/{}'.format(meter_id)
        # availability_topic = '~online'
        # for sensor_id in range(0, len(meters_sensors)):
            # unique_id = '{}-emeter-{}-{}'.format(
                # id,
                # meters_sensors[sensor_id],
                # meter_id
            # )
            # config_topic = '{}/sensor/{}-{}-{}/config'.format(
                # disc_prefix,
                # id,
                # meters_sensors[sensor_id],
                # meter_id
            # )
            # sensor_name = '{} {} {}'.format(
                # device_name,
                # meters_sensors[sensor_id].capitalize(),
                # meter_id
            # )
            # state_topic = '~emeter/{}/{}'.format(
                # meter_id,
                # meters_sensors[sensor_id]
            # )
            # payload = '{\"name\":\"' + sensor_name + '\",' \
                # '\"stat_t\":\"' + state_topic + '\",' \
                # '\"unit_of_meas\":\"' + meters_sensors_units[sensor_id] + '\",' \
                # '\"val_tpl\":\"' + meters_sensors_templates[sensor_id] + '\",' \
                # '\"dev_cla\":\"' + meters_sensors_classes[sensor_id] + '\",' \
                # '\"avty_t\":\"' + availability_topic + '\",' \
                # '\"pl_avail\":\"true\",' \
                # '\"pl_not_avail\":\"false\",' \
                # '\"uniq_id\":\"' + unique_id + '\",' \
                # '\"qos\":\"' + str(qos) + '\",' \
                # '\"dev\": {\"ids\": [\"' + mac + '\"],' \
                # '\"name\":\"' + device_name + '\",' \
                # '\"mdl\":\"' + model + '\",' \
                # '\"sw\":\"' + fw_ver + '\",' \
                # '\"mf\":\"' + ATTR_MANUFACTURER + '\"},' \
                # '\"~\":\"' + default_topic + '\"}'
            # service_data = {
                # 'topic': config_topic,
                # 'payload': payload,
                # 'retain': retain,
                # 'qos': qos
            # }
            # hass.services.call('mqtt', 'publish', service_data, False)
