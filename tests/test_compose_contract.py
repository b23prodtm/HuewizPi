"""Static contract tests on docker-compose.yml (root = balena deploy button).
Stdlib only, no Docker daemon, no secrets read (only emptiness of secret keys).
These pin the port plan and coordinator gate Tina validated on hardware:
Homebridge UI 8581 behind homepage 80, deCONZ 8082, Z2M frontend 8080,
Mosquitto 1883, Passbolt 8088/8443.
"""
import re, unittest
from _repo import repo_root

ROOT = repo_root()
COMPOSE = (ROOT / "docker-compose.yml").read_text()

def service_block(name):
    m = re.search(rf"^  {re.escape(name)}:\n(.*?)(?=^  [a-z][a-z0-9-]*:\n|^volumes:)", COMPOSE, re.M | re.S)
    assert m, f"service {name} missing"
    return m.group(1)

class Services(unittest.TestCase):
    def test_expected_services(self):
        for s in ["deconz", "homebridge", "homepage", "wifi-spot", "db",
                  "passbolt", "mosquitto", "zigbee2mqtt"]:
            service_block(s)
    def test_host_ports_unique_and_planned(self):
        ports = re.findall(r'-\s*"(\d+):\d+"', COMPOSE)
        self.assertEqual(len(ports), len(set(ports)), f"duplicate host port in {ports}")
        for p in ["8082", "4443", "8088", "8443", "1883", "8080"]:
            self.assertIn(p, ports)
    def test_homepage_proxies_homebridge_on_80(self):
        b = service_block("homepage")
        self.assertIn("listen 80;", b)
        self.assertIn("proxy_pass http://127.0.0.1:8581;", b)
        self.assertIn("__DOLLAR__", b)  # balena does not unescape $$ (issue #66)
    def test_hotspot_captive_portal_choice_page(self):
        # Issue #77: hotspot clients see the choice page before
        # Homebridge; LAN/public keep Homebridge on port 80.
        b = service_block("homepage")
        for frag in ["geo __DOLLAR__remote_addr __DOLLAR__huewiz_hotspot_client",
                     "192.168.42.0/24 1;", "10.3.0.0/24 1;",
                     "location @huewiz_portal",
                     "__DOLLAR__host:8581", "__DOLLAR__host:8443",
                     "__DOLLAR__host:8082", "__DOLLAR__host:8080",
                     "__DOLLAR__host:8081",
                     "/generate_204", "/hotspot-detect.html", "/ncsi.txt",
                     "/connecttest.txt", "/success.txt",
                     "proxy_pass http://127.0.0.1:8581;"]:
            self.assertIn(frag, b)
        tpl = (ROOT / "docker-compose.template").read_text()
        self.assertIn("location @huewiz_portal", tpl)

    def test_wifi_spot_s6_scripts_executable_in_image(self):
        # Issue #77: committed modes of wifi-spot/run and 30-config are
        # 100644; the image must chmod s6 scripts after COPY root/ /.
        for name in ["Dockerfile.armhf", "Dockerfile.aarch64",
                     "Dockerfile.x86_64", "Dockerfile.template"]:
            text = (ROOT / name).read_text()
            self.assertIn("COPY root/ /", text, name)
            self.assertIn("for f in /etc/cont-init.d/* /etc/services.d/*/run",
                          text, name)
            self.assertIn("find /etc/services.d -name health-check", text, name)
            self.assertIn('chmod 0755 "$f"', text, name)
            self.assertLess(text.index("COPY root/ /"),
                            text.index("for f in /etc/cont-init.d"), name)

    def test_homebridge_healthcheck_8581(self):
        self.assertIn("127.0.0.1:8581", service_block("homebridge"))
    def test_homebridge_image_pinned_armv7(self):
        # latest dropped linux/arm/v7 after 2026-12-22 (issue #73)
        self.assertIn("image: homebridge/homebridge:2026-12-22", service_block("homebridge"))
        self.assertNotIn("homebridge/homebridge:latest", COMPOSE)
        for name in ["docker-compose.template", "docker-compose.armhf",
                     "docker-compose.aarch64", "docker-compose.x86_64"]:
            text = (ROOT / name).read_text()
            self.assertIn("image: homebridge/homebridge:2026-12-22", text, name)
            self.assertNotIn("homebridge/homebridge:latest", text, name)
    def test_passbolt_db_wiring_names_in_sync(self):
        db, pb = service_block("db"), service_block("passbolt")
        self.assertIn("MYSQL_DATABASE: passbolt", db)
        self.assertIn("DATASOURCES_DEFAULT_DATABASE: passbolt", pb)
        self.assertIn("DATASOURCES_DEFAULT_HOST: db", pb)
        self.assertIn('"8088:80"', pb); self.assertIn('"8443:443"', pb)
    def test_compose_secrets_ship_empty(self):
        for key in ["MYSQL_ROOT_PASSWORD", "MYSQL_PASSWORD", "DATASOURCES_DEFAULT_PASSWORD"]:
            m = re.search(rf"^\s*{key}:\s*(.*)$", COMPOSE, re.M)
            self.assertIsNotNone(m, key)
            self.assertEqual(m.group(1).strip().strip('"\''), "", f"{key} must stay empty in compose")
    def test_no_balena_placeholders_in_root_compose(self):
        self.assertNotIn("%%BALENA", COMPOSE)
        self.assertNotIn("%%PRIMARY", COMPOSE)

class CoordinatorGate(unittest.TestCase):
    def test_default_is_deconz_everywhere(self):
        self.assertEqual(COMPOSE.count("HUEWIZPI_COORDINATOR: deconz"), 3)
    def test_deconz_idles_in_zigate_mode(self):
        b = service_block("deconz")
        self.assertIn('= zigate', b); self.assertIn("sleep infinity", b)
        self.assertIn("/dev/ttyAMA0", b); self.assertIn('"8082:8080"', b)
    def test_zigbee2mqtt_zigate_contract(self):
        b = service_block("zigbee2mqtt")
        for frag in ["ZIGBEE2MQTT_CONFIG_SERIAL_ADAPTER: zigate",
                     "ZIGBEE2MQTT_CONFIG_SERIAL_PORT: /dev/ttyAMA0",
                     "ZIGBEE2MQTT_CONFIG_MQTT_SERVER: mqtt://mosquitto:1883",
                     'ZIGBEE2MQTT_CONFIG_PERMIT_JOIN: "false"',
                     '"8080:8080"']:
            self.assertIn(frag, b)
    def test_mosquitto_port(self):
        self.assertIn('"1883:1883"', service_block("mosquitto"))
    def test_mosquitto_conf_local_only_documented(self):
        conf = (ROOT / "mosquitto" / "mosquitto.conf").read_text()
        self.assertIn("listener 1883", conf)
        self.assertIn("allow_anonymous true", conf)  # pinned: changing auth must update README/tests

class TemplateParity(unittest.TestCase):
    def test_template_differs_only_in_placeholders(self):
        tpl = (ROOT / "docker-compose.template").read_text()
        a = COMPOSE.replace("Dockerfile.armhf", "Dockerfile.%%BALENA_ARCH%%") \
                   .replace("linuxserver/mariadb:10.6.13", "%%PRIMARY_HUB%%:%%PRIMARY_TAG%%")
        self.assertEqual(a, tpl)

if __name__ == "__main__":
    unittest.main()
