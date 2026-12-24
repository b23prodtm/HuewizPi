FROM eclipse-mosquitto:2

COPY mosquitto.conf /mosquitto/config/huewizpi.conf
COPY entrypoint.sh /usr/local/bin/huewizpi-mosquitto-entrypoint.sh
RUN chmod +x /usr/local/bin/huewizpi-mosquitto-entrypoint.sh

ENTRYPOINT ["/usr/local/bin/huewizpi-mosquitto-entrypoint.sh"]
