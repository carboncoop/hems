#!/bin/bash
sudo umount ./tmp/imgmnt
sudo losetup -d /dev/loop0
rm ./tmp/*.img
rm config.json
rm balena-hotspot
