#!/bin/bash
BALENA_UUID=`uuidgen|tr -d '-'`
BALENA_UUID_SHORT=`echo $BALENA_UUID|cut -c1-4`
balena device register carboncoop-hems-staging --uuid $BALENA_UUID
BALENA_NAME=`balena device $BALENA_UUID|head -n 1|cut -c4-|tr ' ' '-'|tr A-Z a-z`
cp carboncoop-raspberrypi3-hems-sdcard.img tmp/$BALENA_NAME.img
#balena config generate --device $BALENA_UUID --version $1 -a carboncoop-hems-staging --deviceType raspberrypi3 --network ethernet --appUpdatePollInterval 10 -o config.json
balena os configure ./tmp/$BALENA_NAME.img --device $BALENA_UUID --config config.json

WIFI_UUID=`uuidgen`

sudo losetup -P /dev/loop0 ./tmp/$BALENA_NAME.img
sudo mount /dev/loop0p1 ./tmp/imgmnt

echo "[connection]
id=balena-hotspot
uuid=$WIFI_UUID
type=wifi
autoconnect=false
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
powersave=0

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
method=auto">./balena-hotspot

sudo mv balena-hotspot ./tmp/imgmnt/system-connections/

echo $BALENA_UUID","$BALENA_NAME","

sudo umount tmp/imgmnt
sudo losetup -d /dev/loop0
