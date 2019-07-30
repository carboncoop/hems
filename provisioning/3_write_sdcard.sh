#This is an example of how to use dd to copy a single disk image. You should carefully indentify the block device to use and insert this
#in place of sdXXX.
sudo dd if=./tmp/$BALENA_NAME.img of=/dev/sdXXX bs=4M status=progress
