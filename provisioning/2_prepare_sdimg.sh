#!/bin/bash
# Run as root to avoid any issues
# You need to install the following dependencies:
#  * losetup 
#  * balena-cli (https://github.com/balena-io/balena-cli/blob/master/INSTALL.md)

# Generate UUID for new Balena device
BALENA_UUID=`uuidgen|tr -d '-'`
BALENA_UUID_SHORT=`echo $BALENA_UUID|cut -c1-4`

# Register (create) new Balena device
balena device register carboncoop-hems-staging --uuid $BALENA_UUID

# Extract balena device short name
BALENA_NAME=`balena device $BALENA_UUID|head -n 1|cut -c4-|tr ' ' '-'|tr A-Z a-z`

# Make copy of base image for provisioning
mkdir tmp -p
mkdir tmp/imgmnt -p
cp carboncoop-raspberrypi3-hems-sdcard.img tmp/$BALENA_NAME.img

#** This line is no longer required but has been retained to show alternative way of configuring - its disadvantage is that the BalenaOS version needs to be determined from the image or otherwise
#** balena config generate --device $BALENA_UUID --version $BALENAOS_VERSION -a carboncoop-hems-staging --deviceType raspberrypi3 --network ethernet --appUpdatePollInterval 10 -o config.json

# Provision the disk image with a config.json
balena os configure ./tmp/$BALENA_NAME.img --device $BALENA_UUID --config config.json

# Create a UUID to use for the wifi interface
WIFI_UUID=`uuidgen`

# Create a connection profile for the wifi access point
# ref: https://developer.gnome.org/NetworkManager/stable/nm-settings.html
echo "[connection]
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
method=auto">./balena-hotspot

# Find an available loopback device
AVAILABLE_LOOPBACK_DEVICE=`sudo losetup -f`

# Make a folder to mount in
sudo mkdir -p ./tmp/imgmnt

# Mount the disk image on a loopback device 
sudo losetup -P $AVAILABLE_LOOPBACK_DEVICE ./tmp/$BALENA_NAME.img
sudo mount ${AVAILABLE_LOOPBACK_DEVICE}p1 ./tmp/imgmnt

# Copy the Wifi AP connection profile to the disk image 
sudo cp balena-hotspot ./tmp/imgmnt/system-connections/

# Unmount the disk image
sudo umount tmp/imgmnt
sudo losetup -d /dev/loop0

zip -r ./tmp/$BALENA_NAME.img.zip ./tmp/$BALENA_NAME.img
rm ./tmp/$BALENA_NAME.img

# Copy the image/device information to a file for use in labelling etc.
if [ -f "./tmp/$BALENA_NAME.img.zip" ]; then
    echo $BALENA_UUID","$BALENA_NAME","`date -Iseconds` >>./devices.log
fi
