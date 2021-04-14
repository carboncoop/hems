ARG ha_machine_name=raspberrypi3
FROM balenalib/${ha_machine_name}-python:3.8-build
WORKDIR /usr/src/app
RUN pip install dbus-python requests
COPY network.py network.py
COPY utils utils

