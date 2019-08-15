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

If an image exists already you can start at 2.
```
#. Login to balena-cli with `balena login`
#. Run 1_download_sdimg.sh to download latest image (this only needs to be done once in any session).
#. Run 2_prepare_sdimg.sh to create a new device on balena and generate an image for this device. The image will be named using the balena name e.g. happy-lion.img.
#. Modify the command found in 3_write_sdcard.sh to use dd to burn the image to an SD card.
#. 4_cleanup.sh will clean up temporary files and remove mounts. This can be run to reset the session.
```
