import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


CLI = Path(__file__).resolve().parents[1] / "local-ollama"


class CleanupTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.state = self.root / "state"
        self.state.mkdir()
        self.models = self.root / "models"
        self.models.mkdir()
        self.env = {**os.environ, "LOCAL_OLLAMA_STATE_DIR": str(self.state),
                    "LOCAL_OLLAMA_MODELS": str(self.models)}

    def call(self, *args):
        proc = subprocess.run([sys.executable, str(CLI), *args, "--json"],
                              env=self.env, text=True, capture_output=True, timeout=8)
        return proc.returncode, json.loads(proc.stdout)

    def test_cleanup_ignores_a_stale_record_for_an_unrelated_process(self):
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"],
                                 start_new_session=True)
        self.addCleanup(child.wait, 5)
        self.addCleanup(child.terminate)
        (self.state / "server.json").write_text(json.dumps({
            "pid": child.pid, "port": 12345, "started": "not this process",
            "models_dir": str(self.models),
        }))
        runtime = self.state / "runtime"
        runtime.mkdir()
        (runtime / ".local-ollama").touch()
        log = runtime / "ollama.log"
        log.write_text("log data")
        weight = self.models / "weight"
        weight.write_text("model data")
        status, dry = self.call("cleanup", "--disk", "--dry-run")
        self.assertEqual(status, 0)
        self.assertEqual(dry["runtime_bytes_to_remove"], 8)
        self.assertTrue(log.exists())
        status, result = self.call("cleanup", "--disk")
        self.assertEqual(status, 0)
        self.assertFalse(result["stopped"])
        self.assertFalse(runtime.exists())
        self.assertIsNone(child.poll())
        self.assertEqual(weight.read_text(), "model data")

    def test_disk_cleanup_rejects_an_overlapping_model_directory(self):
        weight_dir = self.state / "runtime/models"
        weight_dir.mkdir(parents=True)
        weight = weight_dir / "weight"
        weight.write_text("model data")
        self.env["LOCAL_OLLAMA_MODELS"] = str(weight_dir)
        status, result = self.call("cleanup", "--disk")
        self.assertEqual(status, 1)
        self.assertEqual(result["error"]["code"], "overlapping_paths")
        self.assertEqual(weight.read_text(), "model data")

    def test_disk_cleanup_refuses_a_symlinked_runtime(self):
        foreign = self.root / "foreign"
        foreign.mkdir()
        file = foreign / "keep"
        file.touch()
        (self.state / "runtime").symlink_to(foreign, target_is_directory=True)
        status, result = self.call("cleanup", "--disk")
        self.assertEqual(status, 1)
        self.assertEqual(result["error"]["code"], "invalid_state")
        self.assertTrue(file.exists())

    def test_does_not_remove_an_unmarked_runtime_directory(self):
        runtime = self.state / "runtime"
        runtime.mkdir()
        keep = runtime / "other-app.log"
        keep.touch()
        status, result = self.call("cleanup", "--disk")
        self.assertEqual(status, 1)
        self.assertEqual(result["error"]["code"], "invalid_state")
        self.assertTrue(keep.exists())

    def test_reports_busy_during_another_command(self):
        with (self.state / "lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            status, result = self.call("status")
            self.assertEqual(status, 1)
            self.assertEqual(result["error"]["code"], "busy")

    def test_cloud_model_is_refused_before_startup(self):
        status, result = self.call("run", "--model", "example:cloud", "--prompt", "Hello")
        self.assertEqual(status, 1)
        self.assertEqual(result["error"]["code"], "invalid_model")
        self.assertFalse((self.state / "server.json").exists())
