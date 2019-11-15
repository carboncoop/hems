#!/bin/bash
IMAGE_NAME="carboncoop-raspberrypi3-hems-sdcard.img.zip"
LOCAL_PATH="./"$IMAGE_NAME
# Copy the SD image from S3

aws s3 cp s3://opendsr-sdimg/$IMAGE_NAME $LOCAL_PATH
if [[ ! -f $LOCAL_PATH ]] ; then
    echo 'File '$LOCAL_PATH ' is not there, aborting.'
    echo 'Make sure you are logged into aws.'
    echo 'Try running aws configure.'
    exit
fi

unzip carboncoop-raspberrypi3-hems-sdcard.img.zip
rm carboncoop-raspberrypi3-hems-sdcard.img.zip
# Creat a base config.json based on the provided image and device type
balena os build-config $LOCAL_PATH raspberrypi3 --output config.json
