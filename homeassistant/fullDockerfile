ARG balena_machine_name=raspberrypi3
ARG udev=1

FROM balenalib/${balena_machine_name}-debian-python:3.7.2-stretch-build as builder

WORKDIR /wheels

# Disable optional features of HA
ENV INSTALL_TELLSTICK=no INSTALL_OPENALPR=no INSTALL_FFMPEG=no INSTALL_LIBCEC=no INSTALL_SSOCR=no INSTALL_DLIB=no INSTALL_IPERF3=no INSTALL_DEV=yes

# Copy build scripts
COPY ./setup_docker_prereqs ./setup_docker_prereqs
RUN ./setup_docker_prereqs

# Install hass and ven custom component dependencies
COPY ./requirements/requirements.txt ./requirements.txt
RUN pip3 install --upgrade pip wheel && pip3 wheel -r ./requirements.txt

FROM balenalib/${balena_machine_name}-debian-python:3.7.2-stretch-run

WORKDIR /usr/src/app

ENV INSTALL_TELLSTICK=no INSTALL_OPENALPR=no INSTALL_FFMPEG=no INSTALL_LIBCEC=no INSTALL_SSOCR=no INSTALL_DLIB=no INSTALL_IPERF3=no INSTALL_DEV=no UDEV=${udev}

COPY --from=builder /wheels /wheels

RUN /wheels/setup_docker_prereqs

RUN pip3 install --upgrade pip && pip3 install --no-cache-dir -r /wheels/requirements.txt -f /wheels && rm -rf /wheels

# Copy the config files that configuration.yaml includes
COPY config /config
COPY custom_components /config/custom_components

# Copy 
CMD [ "python", "-m", "homeassistant", "--config", "/config" ]
