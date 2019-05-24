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
RUN pip3 install --no-cache-dir https://github.com/carboncoop/volttron/archive/master.zip

# Missing modules generating errors:
RUN pip3 install --no-cache-dir cffi
RUN pip3 install --no-cache-dir sqlalchemy
RUN pip3 install --no-cache-dir aiohttp_cors
RUN pip3 install --no-cache-dir xmltodict
RUN pip3 install --no-cache-dir hass-nabucasa
RUN pip3 install --no-cache-dir zeroconf
RUN pip3 install --no-cache-dir netdisco

# Missing modules that HA installs itself at start but dont' throw errors, 
# worth to keep to speed things up
RUN pip3 install --no-cache-dir pyotp
RUN pip3 install --no-cache-dir PyQRCode
RUN pip3 install --no-cache-dir xmltodict
RUN pip3 install --no-cache-dir hass_nabucasa
RUN pip3 install --no-cache-dir PyQRCode
RUN pip3 install --no-cache-dir mutagen
RUN pip3 install --no-cache-dir distro
RUN pip3 install --no-cache-dir home-assistant-frontend
RUN pip3 install --no-cache-dir gTTS-token

# There is no PyNaCl for alpine we need to build it ourselves
#RUN pip3 install --no-cache-dir PyNaCl
#RUN pip3 install --no-cache-dir py-pynacl

#RUN [ "cross-build-end" ]

WORKDIR /config

# Copy the config files that configuration.yaml includes
COPY ./customize.yaml customize.yaml 
COPY ./groups.yaml groups.yaml
COPY ./scripts.yaml scripts.yaml
COPY ./automations.yaml automations.yaml
COPY ./custom_components custom_components

# Enable udevd for hardware support
ENV UDEV=1

CMD [ "python", "-m", "homeassistant", "--config", "/config" ]
