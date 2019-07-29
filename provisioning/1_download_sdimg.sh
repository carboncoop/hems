#!/bin/bash
aws s3 cp s3://opendsr-sdimg/carboncoop-raspberrypi3-hems-sdcard.img ./carboncoop-raspberrypi3-hems-sdcard.img
balena os build-config carboncoop-raspberrypi3-hems-sdcard.img raspberrypi3 --output config.json
