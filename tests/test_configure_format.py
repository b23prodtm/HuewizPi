import sys, unittest
from _repo import repo_root
sys.path.insert(0, str(repo_root() / "library"))
import configure

class FormatArgv(unittest.TestCase):
    def setUp(self):
        configure.myenv.clear()
    def test_priv_network_trim_and_mask(self):
        var = configure.format_argv(["PRIV_NETWORK", "192.168.42.0/24"])
        self.assertEqual(var[1], "192.168.42")
        self.assertEqual(configure.myenv["PRIV_NETWORK_MASK"], "255.255.255.0")
        self.assertEqual(configure.myenv["PRIV_NETWORK_MASKb"], "24")
    def test_empty_priv_network_uses_default(self):
        var = configure.format_argv(["PRIV_NETWORK", ""])
        self.assertEqual(var[1], "192.168.2")
    def test_wan_network_mask(self):
        configure.format_argv(["WAN_NETWORK", "10.10.0.0/16"])
        self.assertEqual(configure.myenv["WAN_NETWORK_MASK"], "255.255.0.0")
        self.assertEqual(configure.myenv["WAN_NETWORK_MASKb"], "16")
    def test_ipv6_network(self):
        var = configure.format_argv(["PRIV_NETWORK_IPV6", "2a01:db8:0:1::/64"])
        self.assertTrue(var[1].startswith("2a01:db8"))
        self.assertEqual(configure.myenv["PRIV_NETWORK_MASKb6"], "64")
    def test_passthrough_var_unchanged(self):
        self.assertEqual(configure.format_argv(["PRIV_SSID", "HuewizPi"]), ["PRIV_SSID", "HuewizPi"])
    def test_invalid_network_raises(self):
        with self.assertRaises(ValueError):
            configure.format_argv(["PRIV_NETWORK", "not-a-network"])

if __name__ == "__main__":
    unittest.main()
