FROM ghcr.io/koenkk/zigbee2mqtt:latest

COPY entrypoint.sh /usr/local/bin/huewizpi-zigbee2mqtt-entrypoint.sh
RUN chmod +x /usr/local/bin/huewizpi-zigbee2mqtt-entrypoint.sh

ENTRYPOINT ["/usr/local/bin/huewizpi-zigbee2mqtt-entrypoint.sh"]
