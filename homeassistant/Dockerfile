FROM balenalib/raspberrypi3-debian-python:3.7.2-stretch-run

# Disable optional features of HA
ENV INSTALL_TELLSTICK no
ENV INSTALL_OPENALPR no
ENV INSTALL_FFMPEG no
ENV INSTALL_LIBCEC no
ENV INSTALL_SSOCR no
ENV INSTALL_DLIB no
ENV INSTALL_IPERF3 no

WORKDIR /usr/src/app

# Copy build scripts
COPY ./setup_docker_prereqs ./setup_docker_prereqs
RUN ./setup_docker_prereqs

RUN pip3 install --upgrade pip
RUN pip3 install --no-cache-dir homeassistant

# Copy the config files that configuration.yaml includes
COPY ./config ./config

# Install hass and ven custom component dependencies
COPY ./requirements/requirements.txt ./requirements.txt
RUN pip3 install --no-cache-dir -r ./requirements.txt

# Enable udevd for hardware support
ENV UDEV=1

CMD [ "python", "-m", "homeassistant", "--config", "/config" ]
