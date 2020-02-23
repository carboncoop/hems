#!/bin/bash
ARCH_NAME=raspberrypi3
RELEASE=staging
IMAGE_NAME="carboncoop-"$ARCH_NAME"-"$RELEASE"-hems-sdcard.img"

# Copy the SD image from S3
aws s3 cp s3://opendsr-sdimg/${IMAGE_NAME}.zip ./
if [[ ! -f "${IMAGE_NAME}.zip" ]] ; then
    echo 'File '$LOCAL_PATH ' is not there, aborting.'
    echo 'Make sure you are logged into aws.'
    echo 'Try running aws configure.'
    exit
fi

unzip ${IMAGE_NAME}.zip
mv $IMAGE_NAME hems-sdcard.img
rm ${IMAGE_NAME}.zip
# Creat a base config.json based on the provided image and device type
balena os build-config hems-sdcard.img $ARCH_NAME --output config.json --config-network=ethernet
