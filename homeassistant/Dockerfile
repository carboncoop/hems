# Notice:
# When updating this file, please also update virtualization/Docker/Dockerfile.dev
# This way, the development image and the production image are kept in sync.

FROM balenalib/raspberrypi3-debian-python:3.7.2-stretch-run
#RUN [ "cross-build-start" ]
# Uncomment any of the following lines to disable the installation.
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

# Install hass component dependencies
COPY ./requirements.txt ./requirements.txt
RUN pip3 install --no-cache-dir -r ./requirements.txt

#RUN [ "cross-build-end" ]

WORKDIR /config

# Copy the config files that configuration.yaml includes
COPY ./customize.yaml customize.yaml 
COPY ./groups.yaml groups.yaml
COPY ./scripts.yaml scripts.yaml
COPY ./automations.yaml automations.yaml
COPY ./custom_components custom_components
COPY ./configuration.yaml configuration.yaml
COPY ./known_devices.yaml known_devices.yaml

# Install OpenADR_Ven dependencies
COPY ./custom_components/OpenADR_Ven/requirements.txt custom_components/OpenADR_Ven/requirements.txt
RUN pip3 install --ignore-installed --no-cache-dir -r ./custom_components/OpenADR_Ven/requirements.txt


# Enable udevd for hardware support
ENV UDEV=1

CMD [ "python", "-m", "homeassistant", "--config", "/config" ]
