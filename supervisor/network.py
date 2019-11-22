#!/usr/bin/env python
import dbus, uuid, os

## Based on https://www.balena.io/docs/reference/OS/network/2.x/#changing-the-network-at-runtime


def setup_network():
    """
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
        'type': 'wifi',
        'autoconnect':dbus.Boolean(True),
        'autoconnect-retries':'0',
        'interface-name':'wlan0',
        'mdns':'yes',
    })
    
    
    s_wifi = dbus.Dictionary({
        'band':'bg',
        'mac-address-randomization':'0',
        'mode':'ap',
        'ssid': dbus.ByteArray("ccoop-hems-{}".format(BALENA_UUID_SHORT)),
        'powersave':'2',   
    })
    
    
    s_wsec = dbus.Dictionary({
        'key-mgmt': 'wpa-psk',
        'proto':'rsn',
        'psk': $BALENA_NAME,
    })
    
    
    s_ip4 = dbus.Dictionary({
        'method': 'shared'
    })
    
    s_ip6 = dbus.Dictionary({
        'addr-gen-mode':'stable-privacy',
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
    
    settings.AddConnection(con)
