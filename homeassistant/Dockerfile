ARG balena_machine_name=raspberrypi3

FROM balenalib/${balena_machine_name}-debian-python:3.7.2-stretch-build

# Disable optional features of HA
ENV INSTALL_TELLSTICK=no INSTALL_OPENALPR=no INSTALL_FFMPEG=no INSTALL_LIBCEC=no INSTALL_SSOCR=no INSTALL_DLIB=no INSTALL_IPERF3=no

WORKDIR /usr/src/app

# Copy build scripts
COPY ./setup_docker_prereqs ./setup_docker_prereqs
RUN ./setup_docker_prereqs

RUN pip3 install --upgrade pip

# Enable udevd for hardware support
ENV UDEV=1

# Install hass and ven custom component dependencies
COPY ./requirements/requirements.txt ./requirements.txt
RUN pip3 install --no-cache-dir -r ./requirements.txt

# Enable udevd for hardware support
ENV UDEV=1

# Copy the config files that configuration.yaml includes
COPY ./config /config
COPY ./custom_components /config/custom_components

# Copy 
CMD [ "python", "-m", "homeassistant", "--config", "/config" ]
