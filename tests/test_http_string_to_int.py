import sys, types, unittest
from _repo import repo_root
# http_server imports netman -> NetworkManager (D-Bus, hardware-adjacent).
# Stub it: only the pure helper is under test, nothing touches the network.
stub = types.ModuleType("netman")
stub.DEFAULT_GATEWAY = "192.168.42.1"
stub.stop_hotspot = lambda: None
sys.modules.setdefault("netman", stub)
sys.path.insert(0, str(repo_root() / "library" / "src"))
import http_server

class StringToInt(unittest.TestCase):
    def test_valid(self): self.assertEqual(http_server.string_to_int("8581", 80), 8581)
    def test_invalid_falls_back(self): self.assertEqual(http_server.string_to_int("abc", 80), 80)
    def test_empty_falls_back(self): self.assertEqual(http_server.string_to_int("", 8081), 8081)
    def test_negative(self): self.assertEqual(http_server.string_to_int("-1", 80), -1)

if __name__ == "__main__":
    unittest.main()
