#!/bin/bash

# Copy the SD image from S3
aws s3 cp s3://opendsr-sdimg/carboncoop-raspberrypi3-hems-sdcard.img ./carboncoop-raspberrypi3-hems-sdcard.img

# Creat a base config.json based on the provided image and device type 
balena os build-config carboncoop-raspberrypi3-hems-sdcard.img raspberrypi3 --output config.json
