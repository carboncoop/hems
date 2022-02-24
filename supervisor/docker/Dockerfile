ARG ha_machine_name=amd64
FROM balenalib/${ha_machine_name}-python:3.8-build
WORKDIR /usr/src/app
RUN pip install dbus-python requests sentry-sdk
COPY network.py network.py

