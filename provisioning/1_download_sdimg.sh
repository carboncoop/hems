#You need to install:
# aws-cli
# jq

#!/bin/bash

export ARCH_NAME=raspberrypi3
RELEASE=staging
IMAGE_NAME="carboncoop-"$ARCH_NAME"-hems-"$RELEASE"-sdcard.img"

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
export BALENA_OS_VERSION=`aws s3api get-object-tagging --bucket opendsr-sdimg --key carboncoop-raspberrypi4-64-hems-staging-sdcard.img.zip|jq -r '.TagSet|.[]|select(.Key=="BALENA_OS_VERSION")|.Value'`
echo $BALENA_OS_VERSION
