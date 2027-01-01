"""wifi-spot systemctl journal preparation (issue #75).

The systemctl replacement opens /var/log/journal/<unit>.log in append
mode as the caller; on rev1 that looped on a hostapd.log permission
error. cont-init 30-config must prepare the journal directory and the
unit logs before any service starts. The marked block is extracted
from the real script and executed against a temporary directory,
including a pre-existing unwritable log file (restarted container).
"""
import os, pathlib, pwd, grp, stat, subprocess, tempfile, unittest
from _repo import repo_root

ROOT = repo_root()
SCRIPT = ROOT / "root/etc/cont-init.d/30-config"

def journal_block():
    text = SCRIPT.read_text()
    begin = text.index("# BEGIN systemctl journal logs")
    end = text.index("# END systemctl journal logs")
    return text[begin:end]

class JournalPreparation(unittest.TestCase):
    def run_block(self, journal_dir):
        owner = "%s:%s" % (pwd.getpwuid(os.getuid()).pw_name,
                           grp.getgrgid(os.getgid()).gr_name)
        env = dict(os.environ,
                   HUEWIZPI_JOURNAL_DIR=str(journal_dir),
                   HUEWIZPI_JOURNAL_OWNER=owner)
        return subprocess.run(["/bin/bash", "-c", journal_block()],
                              env=env, capture_output=True, text=True,
                              timeout=15)

    def test_block_is_in_cont_init_before_services(self):
        # 30-config runs in cont-init, before 40-initialize-ap (which
        # calls systemctl stop hostapd) and before services.d starts.
        self.assertTrue(SCRIPT.exists())
        self.assertIn("hostapd", journal_block())
        self.assertNotIn("777", journal_block())

    def test_creates_writable_hostapd_log_idempotently(self):
        with tempfile.TemporaryDirectory() as td:
            journal = pathlib.Path(td) / "journal"
            for _ in range(2):
                r = self.run_block(journal)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            log = journal / "hostapd.service.log"
            self.assertTrue(log.exists())
            self.assertEqual(stat.S_IMODE(log.stat().st_mode), 0o664)
            self.assertEqual(stat.S_IMODE(journal.stat().st_mode), 0o775)
            with open(log, "a") as f:
                f.write("append works\n")

    def test_repairs_preexisting_unwritable_log(self):
        with tempfile.TemporaryDirectory() as td:
            journal = pathlib.Path(td) / "journal"
            journal.mkdir()
            log = journal / "hostapd.service.log"
            log.write_text("old\n")
            log.chmod(0o444)
            journal.chmod(0o555)
            r = self.run_block(journal)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(stat.S_IMODE(log.stat().st_mode), 0o664)
            with open(log, "a") as f:
                f.write("append works\n")

if __name__ == "__main__":
    unittest.main()
