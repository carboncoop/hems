FROM homeassistant/raspberrypi3-homeassistant

# Copy the config files that configuration.yaml includes
COPY ./customize.yaml customize.yaml 
COPY ./groups.yaml groups.yaml
COPY ./scripts.yaml scripts.yaml
COPY ./automations.yaml automations.yaml



# Copy any components we may make
# This will break when python version changes
#COPY ./components /usr/local/lib/python3.7/site-packages/homeassistant/components



# Enable udevd for hardware support
ENV UDEV=1



# Add media settings for an external usb drive - Keep it while workinig in #2
# Better to use a label than device name. Create the label: `sudo tune2fs -L extdrivebalena /dev/sdb1`
RUN echo "LABEL=extdrivebalena /mnt/storage ext4 rw,relatime,discard,data=ordered 0 2" >> /etc/fstab



COPY ./start.sh /
RUN chmod +x /start.sh
ENTRYPOINT  /start.sh