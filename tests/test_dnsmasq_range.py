import sys, unittest
from _repo import repo_root
sys.path.insert(0, str(repo_root() / "library" / "src"))
import dnsmasq

class DhcpRange(unittest.TestCase):
    def test_default_pool_excludes_gateway(self):
        self.assertEqual(dnsmasq.get_dhcp_range("192.168.42.1"), "192.168.42.2,192.168.42.254")
    def test_gateway_mid_subnet(self):
        self.assertEqual(dnsmasq.get_dhcp_range("10.0.0.100"), "10.0.0.1,10.0.0.254")
    def test_configured_range_ok(self):
        self.assertEqual(dnsmasq.get_dhcp_range("192.168.42.1", "192.168.42.10,192.168.42.20"),
                         "192.168.42.10,192.168.42.20")
    def test_range_including_gateway_rejected(self):
        with self.assertRaises(ValueError):
            dnsmasq.get_dhcp_range("192.168.42.10", "192.168.42.5,192.168.42.20")
    def test_range_outside_subnet_rejected(self):
        with self.assertRaises(ValueError):
            dnsmasq.get_dhcp_range("192.168.42.1", "192.168.43.10,192.168.43.20")
    def test_reversed_range_rejected(self):
        with self.assertRaises(ValueError):
            dnsmasq.get_dhcp_range("192.168.42.1", "192.168.42.20,192.168.42.10")
    def test_ipv6_gateway_rejected(self):
        with self.assertRaises(ValueError):
            dnsmasq.get_dhcp_range("fe80::1")
    def test_network_address_gateway_rejected(self):
        with self.assertRaises(ValueError):
            dnsmasq.get_dhcp_range("192.168.42.0")
    def test_stop_without_process_is_noop(self):
        dnsmasq.PROCESS = None
        dnsmasq.stop()  # must not raise / touch hardware

if __name__ == "__main__":
    unittest.main()
