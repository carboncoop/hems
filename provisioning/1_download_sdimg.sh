#!/bin/bash

# Copy the SD image from S3
aws s3 cp s3://opendsr-sdimg/carboncoop-raspberrypi3-hems-sdcard.img.zip ./carboncoop-raspberrypi3-hems-sdcard.img.zip
unzip carboncoop-raspberrypi3-hems-sdcard.img.zip

# Creat a base config.json based on the provided image and device type 
balena os build-config carboncoop-raspberrypi3-hems-sdcard.img raspberrypi3 --output config.json
