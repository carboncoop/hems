ARG ha_machine_name=amd64

ARG ha_version
FROM homeassistant/${ha_machine_name}-homeassistant:${ha_version}

#Redundant ARG required for using in both FROM statements and build commands
ARG ha_version
ARG ven_version

WORKDIR /wheels

#RUN apk -v add --no-cache --virtual=build-dependencies git ca-certificates libffi-dev openssl-dev nmap iputils build-base linux-headers tzdata gcc musl-dev libxml2-dev libxslt-dev mariadb-dev postgresql-dev
RUN apk -v add --no-cache sqlite
# Install hass and ven custom component dependencies
#RUN pip3 install --no-cache-dir --upgrade pip-tools pip wheel
#RUN apk -v del build-dependencies && rm -rf /tmp/* /var/tmp/* /var/cache/apk/*

RUN pip3 install pyoadr_ven==${ven_version} pem

# Copy the config files that configuration.yaml includesz
COPY config /config
COPY custom_components /config/custom_components

# Copy automations.yaml symlink
COPY mylinks.tgz /
WORKDIR /
RUN tar xvzf mylinks.tgz

# Copy start.sh script
COPY start.sh /
RUN chmod +x /start.sh

CMD ["/start.sh"]

#CMD ["python3", "-m", "homeassistant", "--config", "/config","--debug"]
