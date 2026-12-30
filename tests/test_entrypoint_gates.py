"""Coordinator-gate entrypoints, run with stubbed commands on PATH.
No GPIO, no UART, no broker, no Zigbee2MQTT binary is ever executed:
sleep/mosquitto/docker-entrypoint.sh are fakes that only echo their argv.
"""
import os, pathlib, subprocess, tempfile, unittest
from _repo import repo_root

ROOT = repo_root()

def run_entrypoint(script, coordinator):
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        for name in ["sleep", "mosquitto", "docker-entrypoint.sh"]:
            p = td / name
            p.write_text(f'#!/bin/sh\necho "STUB {name} $@"\n')
            p.chmod(0o755)
        env = dict(os.environ, PATH=f"{td}:{os.environ['PATH']}")
        if coordinator is None:
            env.pop("HUEWIZPI_COORDINATOR", None)
        else:
            env["HUEWIZPI_COORDINATOR"] = coordinator
        r = subprocess.run(["/bin/sh", str(ROOT / script)], env=env,
                           capture_output=True, text=True, timeout=15)
        return r.returncode, r.stdout + r.stderr

class MosquittoGate(unittest.TestCase):
    def test_default_idles(self):
        rc, out = run_entrypoint("mosquitto/entrypoint.sh", None)
        self.assertEqual(rc, 0); self.assertIn("STUB sleep infinity", out)
        self.assertNotIn("STUB mosquitto", out)
    def test_deconz_idles(self):
        _, out = run_entrypoint("mosquitto/entrypoint.sh", "deconz")
        self.assertIn("STUB sleep infinity", out)
    def test_unknown_value_idles(self):
        _, out = run_entrypoint("mosquitto/entrypoint.sh", "bogus")
        self.assertIn("STUB sleep infinity", out)
    def test_zigate_starts_broker(self):
        rc, out = run_entrypoint("mosquitto/entrypoint.sh", "zigate")
        self.assertEqual(rc, 0)
        self.assertIn("STUB mosquitto -c /mosquitto/config/huewizpi.conf", out)

class Zigbee2MqttGate(unittest.TestCase):
    def test_default_idles_without_touching_uart(self):
        rc, out = run_entrypoint("zigbee2mqtt/entrypoint.sh", None)
        self.assertEqual(rc, 0); self.assertIn("STUB sleep infinity", out)
        self.assertNotIn("docker-entrypoint", out)
    def test_zigate_hands_over_to_z2m(self):
        # GPIO sysfs absent in CI/sandbox: script must warn, not fail,
        # then exec the (stubbed) upstream entrypoint.
        rc, out = run_entrypoint("zigbee2mqtt/entrypoint.sh", "zigate")
        self.assertEqual(rc, 0)
        self.assertIn("STUB docker-entrypoint.sh /sbin/tini -- node index.js", out)

if __name__ == "__main__":
    unittest.main()
