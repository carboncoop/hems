ARG ha_machine_name=amd64
ARG ha_version

FROM carboncoop/${ha_machine_name}-hems-ha-build:latest as builder
FROM homeassistant/${ha_machine_name}-homeassistant:${ha_version}

WORKDIR /usr/src/app

COPY --from=builder /wheels /wheels
COPY --from=builder /wheels/requirements.txt ./requirements.txt

RUN apk add --no-cache ca-certificates nmap iputils libxslt && apk add --no-cache --virtual=build-dependencies gcc musl-dev libffi-dev openssl-dev git make libxml2-dev libxslt-dev
RUN pip3 install --upgrade pip && pip3 install --no-cache-dir -r ./requirements.txt -f /wheels && rm -rf /wheels
RUN apk del build-dependencies && rm -rf /tmp/* /var/tmp/* /var/cache/apk/*

# Copy the config files that configuration.yaml includes
COPY config /config
COPY custom_components /config/custom_components

# Copy 
#CMD [ "python3", "-m", "homeassistant", "--config", "/config" ]
