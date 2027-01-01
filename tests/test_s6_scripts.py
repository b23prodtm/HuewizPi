"""s6 script contract (issue #79).

rev3 failed with s6 `exec run: No such file or directory` for the
portal/wifi-spot services: the scripts used the s6-overlay v2 shebang
`#!/usr/bin/with-contenv bash`, but the image installs s6-overlay
3.1.2.1, which only ships `/command/with-contenv`. A CR in the shebang
would fail the same way, so endings are pinned too.
"""
import unittest
from _repo import repo_root

ROOT = repo_root()
SCRIPTS = [
    "root/etc/cont-init.d/30-config",
    "root/etc/cont-init.d/40-initialize-ap",
    "root/etc/services.d/portal/run",
    "root/etc/services.d/wifi-spot/run",
    "root/etc/services.d/wifi-spot/health-check",
]
DOCKERFILES = ["Dockerfile.armhf", "Dockerfile.aarch64",
               "Dockerfile.x86_64", "Dockerfile.template"]


class S6Scripts(unittest.TestCase):
    def test_shebang_is_s6_v3_with_contenv(self):
        for rel in SCRIPTS:
            first = (ROOT / rel).read_bytes().split(b"\n", 1)[0]
            self.assertEqual(first, b"#!/command/with-contenv bash", rel)

    def test_no_cr_in_s6_scripts(self):
        for rel in SCRIPTS:
            self.assertNotIn(b"\r", (ROOT / rel).read_bytes(), rel)

    def test_image_normalizes_scripts(self):
        # Whatever the checkout state, the image strips CR, rewrites the
        # legacy interpreter path and forces executable modes.
        for name in DOCKERFILES:
            text = (ROOT / name).read_text()
            self.assertIn("COPY root/ /", text, name)
            self.assertIn("sed -i -e 's/\\r$//'", text, name)
            self.assertIn(
                "'1s|^#!/usr/bin/with-contenv|#!/command/with-contenv|'",
                text, name)
            self.assertIn('chmod 0755 "$f"', text, name)
            self.assertLess(text.index("COPY root/ /"),
                            text.index("sed -i"), name)

    def test_gitattributes_pins_lf(self):
        text = (ROOT / ".gitattributes").read_text()
        self.assertIn("root/etc/** text eol=lf", text)
        self.assertIn("scripts/** text eol=lf", text)


if __name__ == "__main__":
    unittest.main()
