#!/usr/bin/env python
import dbus, uuid, os
import logging

logging.basicConfig(level=logging.DEBUG)

if 'BALENA_DEVICE_UUID' in os.environ:
    BALENA_DEVICE_UUID_SHORT=os.environ['BALENA_DEVICE_UUID'][:4]
else:
    BALENA_DEVICE_UUID_SHORT='NOINIT'
    logging.warning('$BALENA_DEVICE_UUID not set in environment! Is device provisioned? Wifi SSID will contain NOINIT.')
    
if 'BALENA_DEVICE_NAME_AT_INIT' in os.environ:
    BALENA_DEVICE_NAME_AT_INIT=os.environ['BALENA_DEVICE_NAME_AT_INIT']
else:
    BALENA_DEVICE_NAME_AT_INIT='initmeplease'
    logging.warning('$BALENA_DEVICE_NAME_AT_INIT not set in environment! Is device provisioned? Wirless password has been set to initmeplease.')

## Based on https://www.balena.io/docs/reference/OS/network/2.x/#changing-the-network-at-runtime
def setup_network():
    """
    This function configures the network on the host by sending messages to the host DBUS.
    
    It broadly maps onto the following nm-settings conf (ref: https://developer.gnome.org/NetworkManager/stable/nm-settings.html). 
    
    If changes are required: to infer DBUS signatures used for marshalling cross-reference nm-settings ref with type signatures defined in https://dbus.freedesktop.org/doc/api/html/group__DBusProtocol.html .
    
    [connection]
    id=balena-hotspot
    uuid=$WIFI_UUID
    type=wifi
    autoconnect=true
    autoconnect-retries=0
    interface-name=wlan0
    permissions=
    secondaries=
    mdns=yes
    [wifi]
    band=bg
    mac-address-blacklist=
    mac-address-randomization=0
    mode=ap
    seen-bssids=
    ssid=ccoop-hems-$BALENA_UUID_SHORT
    powersave=2
    [wifi-security]
    group=
    key-mgmt=wpa-psk
    pairwise=
    proto=rsn
    psk=$BALENA_NAME
    [ipv4]
    dns-search=
    method=shared
    [ipv6]
    addr-gen-mode=stable-privacy
    dns-search=
    method=auto
    """
    
    s_con = dbus.Dictionary({
        'id': 'balena-hotspot',
        'uuid': str(uuid.uuid4()),
        'type': '802-11-wireless',
        'autoconnect':dbus.Boolean(True),
        'autoconnect-retries':dbus.types.Int32(0),
        'interface-name':'wlan0',
        'mdns':dbus.types.Int32(1),
    })
    
    
    s_wifi = dbus.Dictionary({
        'band':'bg',
        'mac-address-randomization':dbus.types.UInt32(0),
        'mode':'ap',
        'ssid': dbus.ByteArray(str("ccoop-hems-{}".format(BALENA_DEVICE_UUID_SHORT)).encode('utf8')),
        'powersave':dbus.types.UInt32(2),   
    })
    
    
    s_wsec = dbus.Dictionary({
        'key-mgmt': 'wpa-psk',
        'proto':dbus.types.Array(['rsn'.encode('utf8')],'s'),
        'psk': BALENA_DEVICE_NAME_AT_INIT,
    })
    
    
    s_ip4 = dbus.Dictionary({
        'method': 'shared'
    })
    
    s_ip6 = dbus.Dictionary({
        'addr-gen-mode':dbus.types.Int32(1),
        'method':'auto',
    })
    
    con = dbus.Dictionary({
        'connection': s_con,
        '802-11-wireless': s_wifi,
        '802-11-wireless-security': s_wsec,
        'ipv4': s_ip4,
        'ipv6': s_ip6,
    })
    
    
    bus = dbus.SystemBus()
    
    proxy = bus.get_object("org.freedesktop.NetworkManager", "/org/freedesktop/NetworkManager/Settings")
    settings = dbus.Interface(proxy, "org.freedesktop.NetworkManager.Settings")
    ##
    logging.debug('Sending network config to host dbus:'+str(con))
    settings.AddConnection(con)

if __name__ == "__main__":
    setup_network()
