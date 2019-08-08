HEMS Provisioning
=================

Requirements
------------
* Install Balena CLI
* Install AWS S3 CLI (upload only)
* AWS IAM account with policy 'hems-image-upload' assigned (upload only).

Instructions
------------
This folder contains the files and scripts used in HEMS provisioning which implement the provisioning flow.

If an image exists already you can start at 1.
```
0a. Run prepare_image.sh to create a deployment image using the local files, application, and .
0b. Upload image to S3 using upload_to_s3.sh.
1. Run create_device.sh to create a new device on balena and copy the config to a new img file. Copy config amends the file ./device_list.csv which can be used to create labels.
2. It is recommended that you print the labels and prepare the devices before writing the SD cards.
3. Burn the SD cards.
4. Put the right SD card in the right device and apply the label.
```