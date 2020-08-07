ARG ha_machine_name=raspberrypi3
FROM balenalib/${ha_machine_name}-debian-python:3-latest-build
WORKDIR /usr/src/app
RUN pip install dbus-python requests
COPY network.py network.py

